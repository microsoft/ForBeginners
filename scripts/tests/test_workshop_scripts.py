import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import sys
import json
import csv


ROOT = Path(__file__).resolve().parents[2]
BASH = shutil.which("bash")


@unittest.skipUnless(BASH, "Bash is required for workshop script tests")
class WorkshopScriptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "calls"
        for command in ("az", "azd"):
            stub = self.bin / command
            stub.write_text(
                '#!/bin/bash\n'
                f'printf "%s\\n" "{command} $*" >> "$TEST_CALLS"\n'
                'if [ "$1" = down ]; then exit 7; fi\n'
                'exit 0\n',
                encoding="utf-8",
            )
            stub.chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
            "TEST_CALLS": str(self.log),
        }

    def run_script(self, name):
        return subprocess.run(
            [BASH, str(ROOT / "scripts" / name)],
            cwd=self.root,
            env=self.env,
            input="y\n",
            text=True,
            capture_output=True,
            timeout=15,
        )

    def environment(self, name):
        folder = self.root / ".azd-setup" / ".azure" / name
        folder.mkdir(parents=True)
        (folder / ".env").write_text("AZURE_RESOURCE_GROUP=disposable-test\n")
        return folder / ".env"

    def test_setup_refuses_to_overwrite_existing_template(self):
        template = self.root / ".azd-setup" / "azure.yaml"
        template.parent.mkdir()
        template.write_text("original template")
        result = self.run_script("2-setup-azd")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(template.read_text(), "original template")
        self.assertFalse(self.log.exists(), result.stdout + result.stderr)

    def test_setup_preserves_upstream_identity_authentication(self):
        source = (
            "param disableLocalAuth bool = true\n"
            "resource aiServiceConnection 'example' = {\n"
            "  authType: 'AAD'\n"
            "  metadata: {}\n"
            "}\n"
        )
        (self.bin / "azd").write_text(
            '#!/bin/bash\n'
            'if [ "$1" = init ]; then\n'
            '  mkdir -p infra/core/ai\n'
            "  cat > infra/core/ai/cognitiveservices.bicep <<'BICEP'\n"
            f"{source}"
            "BICEP\n"
            "fi\n",
            encoding="utf-8",
        )
        result = self.run_script("2-setup-azd")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        bicep = self.root / ".azd-setup/infra/core/ai/cognitiveservices.bicep"
        self.assertEqual(bicep.read_text(), source)

    def test_failed_cleanup_preserves_environment_and_stops_before_logout(self):
        state = self.environment("workshop")
        result = self.run_script("3-teardown-azd")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(state.exists())
        self.assertEqual(
            self.log.read_text().splitlines(),
            ["azd env select workshop", "azd down --purge"],
        )
        self.assertNotIn("Teardown complete!", result.stdout)

    def test_missing_state_does_not_claim_cleanup_or_delete_template(self):
        template = self.root / ".azd-setup"
        template.mkdir()
        result = self.run_script("3-teardown-azd")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(template.exists())
        self.assertFalse(self.log.exists())

    def test_multiple_environments_require_explicit_cleanup(self):
        first = self.environment("first")
        second = self.environment("second")
        result = self.run_script("3-teardown-azd")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())
        self.assertFalse(self.log.exists())

    def test_additional_models_preserves_resources_and_is_idempotent(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        script = scripts / "0-additional-models"
        shutil.copyfile(ROOT / "scripts" / script.name, script)
        (scripts / "0-additional-models.json").write_text(
            '[{"name":"test-model","model":{"name":"test","version":"1"},'
            '"sku":{"name":"Standard","capacity":1}}]'
        )
        infra = self.root / ".azd-setup" / "infra"
        infra.mkdir(parents=True)
        bicep = infra / "main.bicep"
        bicep.write_text(
            "param embedDeploymentCapacity int = 50\n"
            "var aiDeployments = concat(\n"
            "  aiChatModel,\n"
            "  useSearchService ? aiEmbeddingModel : [])\n\n"
            "resource keepMe 'Microsoft.Resources/resourceGroups@2021-04-01' = {\n"
            "  name: 'keep-me'\n"
            "  location: 'eastus'\n"
            "}\n"
        )
        params = infra / "main.parameters.json"
        params.write_text('{"parameters":{}}')
        # A local jq double keeps this regression test independent of package downloads.
        jq = self.root / "jq_stub.py"
        jq.write_text(
            "import json,sys\n"
            "args=sys.argv[1:]\n"
            "value=json.load(sys.stdin if args[0] in ('-r','-c') else open(args[-1]))\n"
            "if args[0]=='empty': pass\n"
            "elif args[0]=='-r': print('test-model')\n"
            "elif args[0]=='-c': print(json.dumps(value,separators=(',',':')))\n"
            "else:\n"
            " value['parameters']['additionalModelDeployments']="
            "{'value':'${ADDITIONAL_MODEL_DEPLOYMENTS=[]}'}\n"
            " print(json.dumps(value))\n"
        )
        wrapper = self.bin / "jq"
        wrapper.write_text('#!/bin/bash\nexec "$TEST_PYTHON" "$TEST_JQ" "$@"\n')
        wrapper.chmod(0o755)
        self.env.update(TEST_PYTHON=Path(sys.executable).as_posix(), TEST_JQ=jq.as_posix())
        first = subprocess.run(
            [BASH, str(script)], cwd=self.root, env=self.env, text=True,
            capture_output=True, timeout=15,
        )
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        transformed = bicep.read_text()
        self.assertIn("@description('Additional model deployments to create')", transformed)
        self.assertIn("resource keepMe", transformed)
        self.assertIn("location: 'eastus'", transformed)
        self.assertIn("additionalModelDeployments", json.loads(params.read_text())["parameters"])
        second = subprocess.run(
            [BASH, str(script)], cwd=self.root, env=self.env, text=True,
            capture_output=True, timeout=15,
        )
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(bicep.read_text(), transformed)


class ProductGenerationTests(unittest.TestCase):
    def test_catalogue_keeps_every_sku_and_can_be_regenerated(self):
        source = ROOT / "data" / "zava"
        with (source / "products.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            shutil.copyfile(source / "products.csv", folder / "products.csv")
            for _ in range(2):
                result = subprocess.run(
                    [sys.executable, str(source / "generate_product_files.py")],
                    cwd=folder, capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                files = list((folder / "products").glob("*.md"))
                self.assertEqual(len(files), len(rows))
                content = "\n".join(file.read_text(encoding="utf-8") for file in files)
                for row in rows:
                    self.assertIn(f"**SKU:** {row['sku']}  \n", content)

    def test_ambiguous_names_and_skus_fail_before_writing(self):
        source = ROOT / "data" / "zava"
        with (source / "products.csv").open(encoding="utf-8", newline="") as file:
            row = next(csv.DictReader(file))
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            with (folder / "products.csv").open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=row.keys())
                writer.writeheader()
                writer.writerows([row, row])
            result = subprocess.run(
                [sys.executable, str(source / "generate_product_files.py")],
                cwd=folder, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("distinct filenames", result.stderr)
            self.assertFalse((folder / "products").exists())


@unittest.skipUnless(shutil.which("pwsh"), "PowerShell is required for credential setup tests")
class CredentialSetupTests(unittest.TestCase):
    def test_native_failures_stop_before_success_or_further_changes(self):
        wrapper = r"""
function azd {
    $global:LASTEXITCODE=0
    switch ($args[2]) {
        'AZURE_SUBSCRIPTION_ID' { '11111111-2222-3333-4444-555555555555' }
        default { 'offline-fixture' }
    }
}
function Read-Host {
    param($Prompt, [switch]$AsSecureString)
    if ($AsSecureString) {
        ConvertTo-SecureString 'sample-password' -AsPlainText -Force
    } else { 'sample-user' }
}
function az {
    $operation = $args[0..1] -join ' '
    if ($operation -in @('containerapp secret', 'containerapp revision')) {
        $operation = $args[0..2] -join ' '
    }
    [IO.File]::AppendAllText($env:TEST_CALLS, "$operation`n")
    $global:LASTEXITCODE=0
    if ($operation -eq $env:TEST_FAILURE) {
        $global:LASTEXITCODE=7
        return
    }
    if ($operation -eq 'account show') { '{"user":{"name":"offline-fixture"}}' }
    if ($operation -eq 'containerapp revision list') { 'sample-revision' }
}
& $args[0]
"""
        target = ROOT / ".azd-setup" / "scripts" / "setup_credential.ps1"
        failures = (
            "account set", "containerapp secret set", "containerapp update",
            "containerapp revision list", "containerapp revision restart", "",
        )
        for failure in failures:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temp:
                folder = Path(temp)
                script = folder / "run.ps1"
                script.write_text(wrapper, encoding="utf-8")
                log = folder / "calls"
                result = subprocess.run(
                    [shutil.which("pwsh"), "-NoProfile", "-NonInteractive",
                     "-File", str(script), str(target)],
                    cwd=folder, capture_output=True, text=True, encoding="utf-8",
                    timeout=30, env={**os.environ, "TEST_FAILURE": failure,
                                     "TEST_CALLS": str(log)},
                )
                calls = log.read_text().splitlines()
                if failure:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(calls[-1], failure)
                    self.assertNotIn("Successfully restarted", result.stdout)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(calls[-1], "containerapp revision restart")
                    self.assertIn("Successfully restarted", result.stdout)


class EnvironmentWriterTests(unittest.TestCase):
    def run_writer(self, dialect, folder, exit_code=0):
        target = ROOT / ".azd-setup" / "scripts" / f"write_env.{dialect}"
        if dialect == "sh":
            binary = folder / "azd"
            binary.write_text(
                '#!/bin/bash\n'
                'if [[ "$2" == get-values ]]; then exit "$TEST_AZD_EXIT"; fi\n'
                'echo sample-value\n',
                encoding="utf-8",
            )
            binary.chmod(0o755)
            command = [BASH, str(target)]
        else:
            escaped_target = str(target).replace("'", "''")
            command = [
                shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command",
                "function azd { "
                "if ($args[1] -eq 'get-values') { "
                "$global:LASTEXITCODE=[int]$env:TEST_AZD_EXIT; return }; "
                "$global:LASTEXITCODE=0; 'sample-value' }; "
                f"& '{escaped_target}'",
            ]
        return subprocess.run(
            command, cwd=folder, capture_output=True, text=True, timeout=30,
            env={**os.environ, "PATH": str(folder) + os.pathsep + os.environ["PATH"],
                 "TEST_AZD_EXIT": str(exit_code)},
        )

    def check_writers(self, scenario):
        if not BASH and not shutil.which("pwsh"):
            self.skipTest("Bash or PowerShell is required for environment writer tests")
        for dialect, command in (("sh", BASH), ("ps1", shutil.which("pwsh"))):
            if not command:
                continue
            with self.subTest(dialect=dialect), tempfile.TemporaryDirectory() as temp:
                scenario(dialect, Path(temp))

    def test_missing_source_directory_fails(self):
        def scenario(dialect, folder):
            result = self.run_writer(dialect, folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((folder / "src" / ".env").exists())
        self.check_writers(scenario)

    def test_unavailable_environment_preserves_existing_configuration(self):
        def scenario(dialect, folder):
            (folder / "src").mkdir()
            config = folder / "src" / ".env"
            config.write_text("KEEP=original\n")
            result = self.run_writer(dialect, folder, exit_code=9)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(config.read_text(), "KEEP=original\n")
            self.assertIn("not changed", result.stderr)
        self.check_writers(scenario)

    def test_selected_environment_is_written(self):
        def scenario(dialect, folder):
            (folder / "src").mkdir()
            result = self.run_writer(dialect, folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            config = (folder / "src" / ".env").read_text(encoding="utf-8-sig")
            self.assertIn("AZURE_EXISTING_AIPROJECT_ENDPOINT=sample-value", config)
            self.assertIn("AZURE_AI_EMBED_DIMENSIONS=sample-value", config)
        self.check_writers(scenario)


if __name__ == "__main__":
    unittest.main()

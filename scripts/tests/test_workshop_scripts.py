import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import sys
import json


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


if __name__ == "__main__":
    unittest.main()

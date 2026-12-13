$resolver = Join-Path $PSScriptRoot '..\resolve_model_quota.ps1'
$caller = Join-Path $PSScriptRoot '..\set_default_models.ps1'

function az { throw 'Live Azure CLI calls are forbidden in these tests.' }
function azd { throw 'Live azd calls are forbidden in these tests.' }

Describe 'Model quota command safety' {
    BeforeEach {
        $global:QuotaTest = @{
            Calls = @()
            ExitCode = 0
            AzdExitCode = 0
            Json = '[{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":0,"limit":100}]'
            Input = @('1')
        }
        $parameters = @{
            Location = 'eastus'
            Model = 'gpt-4o-mini'
            Format = 'OpenAI'
            DeploymentType = 'GlobalStandard'
            CapacityEnvVarName = 'AZURE_AI_AGENT_DEPLOYMENT_CAPACITY'
            Capacity = 80
        }
        Mock az {
            $global:QuotaTest.Calls += ,@('az', $args)
            $global:LASTEXITCODE = $global:QuotaTest.ExitCode
            $global:QuotaTest.Json
        }
        Mock azd {
            $global:QuotaTest.Calls += ,@('azd', $args)
            $global:LASTEXITCODE = $global:QuotaTest.AzdExitCode
        }
        Mock Read-Host {
            $value = $global:QuotaTest.Input[0]
            $global:QuotaTest.Input = @($global:QuotaTest.Input | Select-Object -Skip 1)
            $value
        }
    }

    It 'rejects unsafe arguments before invoking either CLI' {
        foreach ($key in @('Location', 'Model', 'Format', 'DeploymentType', 'CapacityEnvVarName')) {
            foreach ($value in @('eastus&calc.exe', 'x|y', 'x;y', 'x"y', "x'y", 'x y', "x`ry", "x`ny", '--help')) {
                $invalid = $parameters.Clone()
                $invalid[$key] = $value
                try {
                    $errors = @(& $resolver @invalid 2>&1 | Where-Object { $_ -is [System.Management.Automation.ErrorRecord] })
                } catch {
                    $errors = @($_)
                }
                $errors.Count | Should BeGreaterThan 0
                $global:QuotaTest.Calls.Count | Should Be 0
            }
        }
        foreach ($value in @(0, -1)) {
            $invalid = $parameters.Clone()
            $invalid.Capacity = $value
            try {
                $errors = @(& $resolver @invalid 2>&1 | Where-Object { $_ -is [System.Management.Automation.ErrorRecord] })
            } catch {
                $errors = @($_)
            }
            $errors.Count | Should BeGreaterThan 0
        }
        $global:QuotaTest.Calls.Count | Should Be 0
    }

    It 'selects the first literal case-sensitive quota match without a query' {
        $global:QuotaTest.Json = '[{"name":{"value":"openai.GlobalStandard.gpt-4o-mini"},"currentValue":0,"limit":0},{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":0,"limit":100},{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":0,"limit":0}]'
        & $resolver @parameters
        $LASTEXITCODE | Should Be 0
        $global:QuotaTest.Calls.Count | Should Be 1
        ($global:QuotaTest.Calls[0][1] -contains '--query') | Should Be $false
    }

    It 'supports Microsoft models and embedding capacity keys' {
        $parameters.Model = 'Phi-4'
        $parameters.Format = 'Microsoft'
        $parameters.DeploymentType = 'Standard'
        $parameters.CapacityEnvVarName = 'AZURE_AI_EMBED_DEPLOYMENT_CAPACITY'
        $global:QuotaTest.Json = '[{"name":{"value":"Microsoft.Standard.Phi-4"},"currentValue":0,"limit":100}]'
        & $resolver @parameters
        $LASTEXITCODE | Should Be 0
    }

    It 'fails closed on command errors, malformed JSON, and missing quota' {
        $global:QuotaTest.ExitCode = 1
        & $resolver @parameters 2>$null
        $LASTEXITCODE | Should Be 1
        $global:QuotaTest.ExitCode = 0
        foreach ($json in @('not JSON', '[]')) {
            $global:QuotaTest.Json = $json
            & $resolver @parameters 2>$null
            $LASTEXITCODE | Should Be 1
        }
    }

    It 'only saves a capacity within the available quota' {
        $global:QuotaTest.Json = '[{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":10,"limit":30}]'
        $global:QuotaTest.Input = @('bad', '0', '21', '20')
        & $resolver @parameters
        $LASTEXITCODE | Should Be 0
        $global:QuotaTest.Calls.Count | Should Be 2
        ($global:QuotaTest.Calls[1][1] -join ' ') | Should Be 'env set AZURE_AI_AGENT_DEPLOYMENT_CAPACITY 20'
    }

    It 'fails when saving capacity fails or no capacity is available' {
        $global:QuotaTest.Json = '[{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":10,"limit":30}]'
        $global:QuotaTest.AzdExitCode = 1
        & $resolver @parameters 2>$null
        $LASTEXITCODE | Should Be 1
        $global:QuotaTest.Calls = @()
        $global:QuotaTest.Json = '[{"name":{"value":"OpenAI.GlobalStandard.gpt-4o-mini"},"currentValue":30,"limit":30}]'
        & $resolver @parameters 2>$null
        $LASTEXITCODE | Should Be 1
        $global:QuotaTest.Calls.Count | Should Be 1
    }
}

Describe 'Model defaults command safety' {
    BeforeEach {
        $global:QuotaTest = @{ Calls = @(); AzExitCode = 0; AzdExitCode = 0 }
        $savedEnvironment = @{}
        $keys = @('AZURE_SUBSCRIPTION_ID', 'AZURE_LOCATION', 'AZURE_EXISTING_AIPROJECT_RESOURCE_ID', 'USE_AZURE_AI_SEARCH_SERVICE',
            'AZURE_AI_AGENT_DEPLOYMENT_NAME', 'AZURE_AI_AGENT_MODEL_NAME', 'AZURE_AI_AGENT_MODEL_VERSION',
            'AZURE_AI_AGENT_MODEL_FORMAT', 'AZURE_AI_AGENT_DEPLOYMENT_SKU', 'AZURE_AI_AGENT_DEPLOYMENT_CAPACITY',
            'AZURE_AI_EMBED_DEPLOYMENT_NAME', 'AZURE_AI_EMBED_MODEL_NAME', 'AZURE_AI_EMBED_MODEL_VERSION',
            'AZURE_AI_EMBED_MODEL_FORMAT', 'AZURE_AI_EMBED_DEPLOYMENT_SKU', 'AZURE_AI_EMBED_DEPLOYMENT_CAPACITY')
        foreach ($key in $keys) {
            $savedEnvironment[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
            [Environment]::SetEnvironmentVariable($key, $null, 'Process')
        }
        $env:AZURE_SUBSCRIPTION_ID = '11111111-2222-3333-4444-555555555555'
        $env:AZURE_LOCATION = 'eastus'
        Mock az {
            $global:QuotaTest.Calls += ,@('az', $args)
            $global:LASTEXITCODE = $global:QuotaTest.AzExitCode
            if ($args[0] -eq 'cognitiveservices') {
                '[{"name":{"value":"OpenAI.GlobalStandard.gpt-5.4-mini"},"currentValue":0,"limit":100},{"name":{"value":"OpenAI.GlobalStandard.text-embedding-3-small"},"currentValue":0,"limit":100}]'
            }
        }
        Mock azd {
            $global:QuotaTest.Calls += ,@('azd', $args)
            $global:LASTEXITCODE = $global:QuotaTest.AzdExitCode
        }
    }

    AfterEach {
        foreach ($key in $keys) {
            [Environment]::SetEnvironmentVariable($key, $savedEnvironment[$key], 'Process')
        }
    }

    It 'rejects malformed subscriptions before any native call' {
        foreach ($value in @('x&calc.exe', 'subscription name', '--help', "11111111-2222-3333-4444-555555555555`n")) {
            $env:AZURE_SUBSCRIPTION_ID = $value
            & $caller 2>$null
            $LASTEXITCODE | Should Be 1
            $global:QuotaTest.Calls.Count | Should Be 0
        }
    }

    It 'preserves existing-project skipping without invoking az' {
        $env:AZURE_EXISTING_AIPROJECT_RESOURCE_ID = '/existing/project'
        & $caller
        $LASTEXITCODE | Should Be 0
        @($global:QuotaTest.Calls | Where-Object { $_[0] -eq 'az' }).Count | Should Be 0
    }

    It 'validates only enabled deployments from any working directory' {
        foreach ($enabled in @('false', 'true')) {
            $global:QuotaTest.Calls = @()
            $env:USE_AZURE_AI_SEARCH_SERVICE = $enabled
            & $caller
            $LASTEXITCODE | Should Be 0
            $expected = 1
            if ($enabled -eq 'true') { $expected = 2 }
            @($global:QuotaTest.Calls | Where-Object { $_[0] -eq 'az' -and $_[1][0] -eq 'cognitiveservices' }).Count | Should Be $expected
        }
    }

    It 'fails closed on environment or subscription command failures' {
        $global:QuotaTest.AzdExitCode = 1
        & $caller 2>$null
        $LASTEXITCODE | Should Be 1
        @($global:QuotaTest.Calls | Where-Object { $_[0] -eq 'az' }).Count | Should Be 0
        $global:QuotaTest.AzdExitCode = 0
        $global:QuotaTest.AzExitCode = 1
        & $caller 2>$null
        $LASTEXITCODE | Should Be 1
        @($global:QuotaTest.Calls | Where-Object { $_[0] -eq 'az' -and $_[1][0] -eq 'cognitiveservices' }).Count | Should Be 0
    }

    It 'rejects unsafe model overrides before the quota command' {
        $env:AZURE_AI_AGENT_MODEL_NAME = "gpt-4o-mini' || 'x"
        & $caller 2>$null
        $LASTEXITCODE | Should Be 1
        @($global:QuotaTest.Calls | Where-Object { $_[0] -eq 'az' -and $_[1][0] -eq 'cognitiveservices' }).Count | Should Be 0
    }
}

Remove-Variable QuotaTest -Scope Global

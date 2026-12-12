$SubscriptionId = ([System.Environment]::GetEnvironmentVariable('AZURE_SUBSCRIPTION_ID', "Process"))
$Location = ([System.Environment]::GetEnvironmentVariable('AZURE_LOCATION', "Process"))

$Errors = 0

if (-not $SubscriptionId) {
    Write-Error "❌ ERROR: Missing AZURE_SUBSCRIPTION_ID"
    $Errors++
}

if (-not $Location) {
    Write-Error "❌ ERROR: Missing AZURE_LOCATION"
    $Errors++
}

if ($Errors -gt 0) {
    exit 1
}

$ParsedSubscriptionId = [guid]::Empty
if ($SubscriptionId.Length -ne 36 -or -not [guid]::TryParseExact($SubscriptionId, 'D', [ref]$ParsedSubscriptionId)) {
    Write-Error "Invalid AZURE_SUBSCRIPTION_ID. Expected a subscription GUID."
    exit 1
}

$defaultEnvVars = @{
    AZURE_AI_EMBED_DEPLOYMENT_NAME = 'text-embedding-3-small'
    AZURE_AI_EMBED_MODEL_NAME = 'text-embedding-3-small'
    AZURE_AI_EMBED_MODEL_FORMAT = 'OpenAI'
    AZURE_AI_EMBED_MODEL_VERSION = '1'
    AZURE_AI_EMBED_DEPLOYMENT_SKU = 'GlobalStandard'
    AZURE_AI_EMBED_DEPLOYMENT_CAPACITY = '50'
    AZURE_AI_AGENT_DEPLOYMENT_NAME = 'gpt-5.4-mini'
    AZURE_AI_AGENT_MODEL_NAME = 'gpt-5.4-mini'
    AZURE_AI_AGENT_MODEL_VERSION = '2026-03-17'
    AZURE_AI_AGENT_MODEL_FORMAT = 'OpenAI'
    AZURE_AI_AGENT_DEPLOYMENT_SKU = 'GlobalStandard'
    AZURE_AI_AGENT_DEPLOYMENT_CAPACITY = '80'
}

$envVars = @{}

foreach ($key in $defaultEnvVars.Keys) {
    $val = [System.Environment]::GetEnvironmentVariable($key, "Process")
    $envVars[$key] = $val
    if (-not $val) {
        $envVars[$key] = $defaultEnvVars[$key]
    }
    azd env set $key $envVars[$key]
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to set environment variable: $key"
        exit 1
    }
}

# --- If we do not use existing AI Project, we don't deploy models, so skip validation ---
$resourceId = [System.Environment]::GetEnvironmentVariable('AZURE_EXISTING_AIPROJECT_RESOURCE_ID', "Process")
if (-not [string]::IsNullOrEmpty($resourceId)) {
    Write-Host "✅ AZURE_EXISTING_AIPROJECT_RESOURCE_ID is set, skipping model deployment validation."
    exit 0
}

$chatDeployment = @{
    name = $envVars.AZURE_AI_AGENT_DEPLOYMENT_NAME
    model = @{
        name = $envVars.AZURE_AI_AGENT_MODEL_NAME
        version = $envVars.AZURE_AI_AGENT_MODEL_VERSION
        format = $envVars.AZURE_AI_AGENT_MODEL_FORMAT
    }
    sku = @{
        name = $envVars.AZURE_AI_AGENT_DEPLOYMENT_SKU
        capacity = $envVars.AZURE_AI_AGENT_DEPLOYMENT_CAPACITY
    } 
    capacity_env_var_name = 'AZURE_AI_AGENT_DEPLOYMENT_CAPACITY'
}



$aiModelDeployments = @($chatDeployment)

$useSearchService = ([System.Environment]::GetEnvironmentVariable('USE_AZURE_AI_SEARCH_SERVICE', "Process"))

if ($useSearchService -eq 'true') {
    $embedDeployment = @{
        name = $envVars.AZURE_AI_EMBED_DEPLOYMENT_NAME
        model = @{
            name = $envVars.AZURE_AI_EMBED_MODEL_NAME
            version = $envVars.AZURE_AI_EMBED_MODEL_VERSION
            format = $envVars.AZURE_AI_EMBED_MODEL_FORMAT
        }
        sku = @{
            name = $envVars.AZURE_AI_EMBED_DEPLOYMENT_SKU
            capacity = $envVars.AZURE_AI_EMBED_DEPLOYMENT_CAPACITY
            min_capacity = 30
        }
        capacity_env_var_name = 'AZURE_AI_EMBED_DEPLOYMENT_CAPACITY'
    }

    $aiModelDeployments += $embedDeployment
}


az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to select the Azure subscription."
    exit 1
}
$ActiveSubscription = az account show --query '[name, id]' --output tsv
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to retrieve the active Azure subscription."
    exit 1
}
Write-Host "🎯 Active Subscription: $ActiveSubscription"

$QuotaAvailable = $true

try {
    Write-Host "🔍 Validating model deployments against quotas..."
} catch {
    Write-Error "❌ ERROR: Failed to validate model deployments. Ensure you have the necessary permissions."
    exit 1
}

foreach ($deployment in $aiModelDeployments) {
    $name = $deployment.name
    $model = $deployment.model.name
    $type = $deployment.sku.name
    $format = $deployment.model.format
    $capacity = $deployment.sku.capacity
    $capacity_env_var_name = $deployment.capacity_env_var_name
    Write-Host "🔍 Validating model deployment: $name ..."
    try {
        & "$PSScriptRoot\resolve_model_quota.ps1" -Location $Location -Model $model -Format $format -Capacity $capacity -CapacityEnvVarName $capacity_env_var_name -DeploymentType $type
    } catch {
        Write-Error "Invalid quota validation parameters for model deployment: $name"
        $QuotaAvailable = $false
        continue
    }

    # Check if the script failed
    if ($LASTEXITCODE -ne 0) {
        Write-Error "❌ ERROR: Quota validation failed for model deployment: $name"
        $QuotaAvailable = $false
    }
}


if (-not $QuotaAvailable) {
    exit 1
} else {
    Write-Host "✅ All model deployments passed quota validation successfully."
    exit 0
}
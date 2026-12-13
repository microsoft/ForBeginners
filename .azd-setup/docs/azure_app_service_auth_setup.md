# Set Up Authentication in Azure App Service

> **Scope:** These steps configure built-in authentication for Azure App Service. This repository's application runs in Azure Container Apps, so this guide does not configure authentication for the sample deployment. See the [deployment guide](deployment.md) for the sample's identity and security information.

This document provides step-by-step instructions to configure Microsoft Entra authentication for an Azure App Service front end.

## Prerequisites

- Access to **Microsoft Entra ID**
- Necessary permissions to create and manage **App Registrations**
  
## Step 1: Add Authentication in Azure App Service configuration

1. Click on `Authentication` from left menu.

![Authentication](./images/azure-app-service-auth-setup/AppAuthentication.png)

2. Click on `+ Add identity provider` to see a list of identity providers.

![Authentication Identity](./images/azure-app-service-auth-setup/AppAuthenticationIdentity.png)

3. Click on `Identity Provider` dropdown to see a list of identity providers.

![Add Provider](./images/azure-app-service-auth-setup/AppAuthIdentityProvider.png)

4. Select `Microsoft Entra ID` from the drop-down list and select the client secret expiration under **App registration**.
> NOTE: If `Create new app registration` is disabled, then go to [Create new app registration](create_new_app_registration.md) and come back to this step to complete the app authentication.

![Add Provider](./images/azure-app-service-auth-setup/AppAuthIdentityProviderAdd.png)

5. Accept the default values and select **Add** to return to the previous page with the identity provider added.

![Add Provider](./images/azure-app-service-auth-setup/AppAuthIdentityProviderAdded.png)

6. You have successfully added app authentication, and now required to log in to access the application.
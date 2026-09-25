To create a Databricks
-- Personal Access Token:
---- I go into my user settings -> Developer -> Personal Access Tokens -> Create Token

-- Service Principal
---- I go into my user settings, and in the menu on the left, I click under the "Workspace Settings", specifically the "Identity and Access" section. Then, I click "Service Principals" and then add/create a "Service Principal". 

Then, in my project, in the environmental variables (in this project, because it is an Azure Function project, that is "local.settings.json" or, for when this is live, the UI for the Azure Function):

  Personal Access Token:
    DATABRICKS_HOST="https://<your-workspace>.azuredatabricks.net"
    DATABRICKS_TOKEN="dapi..."

  Service Principal (OAuth machine-to-machine):
    DATABRICKS_HOST="https://<your-workspace>.azuredatabricks.net"
    DATABRICKS_CLIENT_ID="<service principal application id>"
    DATABRICKS_CLIENT_SECRET="<service principal OAuth secret>"

# Connecting This Repo to Databricks

To let Databricks access this GitHub repo (e.g. for Databricks Git folders / Repos),
the **Databricks GitHub App** must be installed on the repo under my GitHub account.

## Steps

1. Go to: https://github.com/apps/databricks/installations/new
2. When asked where to install, pick **my personal GitHub account** (not an organization).
3. Under **Repository access**, choose **Only select repositories** and select this repo
   (or choose **All repositories** if preferred).
4. Click **Install** and approve any permission prompts.

## Create a Git Folder in Databricks

1. In the Databricks workspace, go to **User Settings → Linked accounts** and link GitHub
   (using the GitHub App option) if it isn't linked already.
2. Go to **Workspace → Create → Git folder**.
3. Paste this repo's GitHub URL, pick **GitHub** as the provider, and name the folder.
4. *(Optional)* Check **Advanced → Sparse checkout mode** and set the **cone pattern** to
   `databricks`. This makes Databricks sync only the `databricks/` folder of this repo
   instead of the whole repo (so the `website/` code isn't pulled in).
5. Click **Create Git folder**.

## Afterwards

- To change which repos Databricks can access later, go to GitHub
  **Settings → Applications → Installed GitHub Apps → Databricks → Configure**.

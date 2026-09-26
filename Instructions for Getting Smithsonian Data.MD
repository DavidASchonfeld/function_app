# Instructions for Getting Smithsonian Data:

0. Smithsonian Data - Information:
https://registry.opendata.aws/smithsonian-open-access/
(Smithsonian Open Access Webpage (https://www.si.edu/openaccess), "Data Hosting Provided by AWS " -> FAQ Section (https://www.si.edu/openaccess/faq) -> Link to their (Outdated) Github (https://github.com/Smithsonian/OpenAccess) -> Has a link to the NEW home for the Data, an AWS (Amazon Web Services) Section (https://registry.opendata.aws/smithsonian-open-access/).

1. Install "AWS CLI" (Command Line Interface)
 - https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html

2. In "Terminal" or "PowerShell", navigate into the correct place to download

3. Using AWS CLI, to look into the folder In "Terminal" or "PowerShell", use the provided AWS CLI command from the Smithsonian Page (https://registry.opendata.aws/smithsonian-open-access/), which is ``aws s3 ls --no-sign-request s3://smithsonian-open-access/``

4. To only look for NMNH (Natural Museum of Natural History):
``aws s3 ls --no-sign-request s3://smithsonian-open-access/metadata/edan/ | grep -i nmnh``

5. To see how much space the files take up in a certain folder: ``aws s3 ls --no-sign-request --recursive --summarize --human-readable s3://smithsonian-open-access/metadata/edan/nmnhpaleo/ | tail -5``

6. See Individual File Names:
``aws s3 ls --no-sign-request --human-readable s3://smithsonian-open-access/metadata/edan/nmnhpaleo/ | head -20``

7. (Many Options)
 - Download 1 File: ``aws s3 cp --no-sign-request s3://smithsonian-open-access/metadata/edan/nmnhpaleo/00.txt ./``
 - Download 1 Folder: ``aws s3 sync --no-sign-request s3://smithsonian-open-access/metadata/edan/nmnhpaleo/ ./nmnhpaleo/``

8. Now in Databricks.com:
In Databricks, click Catalog in the left sidebar.
Open workspace → default. If you don't already have a volume, click Create → Volume, name it smithsonian, and keep the defaults.
Open the volume, click Create directory, and name it nmnhpaleo (or whatever unit you downloaded).
Open that directory, click Upload to this volume, and drag in your .txt files.

9. Create/run a python file (in Databricks) that converts that .txt files (that each host lots of JSON objects) from Smithsonian into SQL tables (becuase Genie Agents need SQL)

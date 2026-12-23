# AutoInsight: create your live link on Render

## 1. Extract the deployment ZIP
On Windows, right-click AutoInsight_Render_Ready.zip > Extract All.
Open the AutoInsight_Render folder. You should see dashboard/, data/,
notebooks/, documentation/, README.md, requirements.txt, render.yaml,
.python-version and .gitignore. Keep the compressed dataset exactly where it is.
Do not upload the ZIP itself.

## 2. Create a GitHub repository
Recommended: use GitHub Desktop to retain folders and hidden configuration files.

1. Sign in at https://github.com/ and install GitHub Desktop from
   https://desktop.github.com/.
2. At https://github.com/new create a **private** repository called
   AutoInsight (or AutoInsight-Render if that name is taken). Add a README
   to initialize the main branch.
3. In GitHub Desktop choose File > Clone repository, select your new
   repository and clone it to a new local folder.
4. Open the cloned folder. Copy the **contents** of the extracted AutoInsight_Render
   folder into it, not the outer folder itself. Replace the initial README when
   Windows asks. Do not copy any uncompressed CSV or the original ZIP.
5. In GitHub Desktop review the Changes list. Use commit summary
   "Deploy final AutoInsight web dashboard" and commit to main.
6. Select Push origin. On GitHub, refresh the repository and verify that
   dashboard/web_app.py, data/cleaned/cleaned_car_sales.csv.gz and
   root requirements.txt are present.

Alternative without GitHub Desktop: on GitHub open the initialized repository,
choose Add file > Upload files, and drag the extracted folders and root files
into the upload area. Commit the changes. Make sure .python-version is present;
if the uploader skipped it, create a file of that exact name at the repository
root containing only 3.12. All deployment files fit within the 25 MiB per-file
browser upload limit. A private repository avoids publicly publishing the
source files and full dataset; Render can deploy from it after you grant access.
Confirm your group's permission and dataset usage terms before public hosting.

## 3. Create a Render web service
1. Sign in at https://dashboard.render.com/ (use your GitHub account if desired).
2. Click New > Web Service.
3. Select Git Provider and connect GitHub; authorize access to the repository.
4. Select AutoInsight (or AutoInsight-Render).
5. Set the options below exactly:

| Setting | Value |
| --- | --- |
| Name | autoinsight-dashboard (choose a unique name if unavailable) |
| Language/runtime | Python 3 |
| Branch | main |
| Region | Singapore if available, otherwise any suitable region |
| Root Directory | Leave blank |
| Build Command | pip install -r requirements.txt |
| Start Command | python dashboard/web_app.py --no-browser |
| Instance Type | Free (if available) |
| Health Check Path (Advanced) | /health |

No manual PORT variable, secrets or database are required. The .python-version
file requests Python 3.12. If Render asks for a different configuration, ensure
the service is a Web Service, not a Static Site.

6. Click Deploy Web Service. Wait for build and deploy logs. If successful,
   Render marks it Live and shows a public HTTPS URL. If logs show a failure,
   check the paths, commands and Python version above.

## 4. Verify the live link
Open the URL in an incognito window (not just the Render account dashboard).
The first screen should show 114,050 listings, 25 brands, 8 countries and
a median asking price of EUR 39,880. Try each of the seven navigation tabs.
Select Germany and Electric, price range 5000–50000, and Apply filters:
570 listings should remain. Open Car finder & comparison, select two cars,
then export CSV. Make sure no login is needed for the lecturer.

The free instance can sleep after inactivity; allow time for the first
request to wake up. It has limited resources, so avoid many concurrent
large exports. This is a student-project demonstration, not a production
service. Check the current Render account plan before committing to charges.

Send the actual generated https://...onrender.com URL to your lecturer with
your report; do not send the sample name as though it were already live.
You can also include a Google Drive link to the original ZIP as a backup.

## Official help
GitHub upload: https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
Render web services: https://render.com/docs/web-services
Render Python versions: https://render.com/docs/python-version
Render free instances: https://render.com/docs/free

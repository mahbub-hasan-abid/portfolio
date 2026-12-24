# Mahbub Hasan — Portfolio
Static HTML/CSS/JavaScript portfolio. No dependencies or paid hosting required.

## Deploy with automatic updates
1. Extract the ZIP and copy everything, **including the hidden .github directory**, into the existing separate `mahbub-hasan-abid/portfolio` repository root. Keep `index.html` at the root. Use Git or a file manager that shows hidden files.
2. Commit and push to the default branch (main).
3. In the repository, open Settings → Pages → Build and deployment → Source → **GitHub Actions**. This is required: branch-based publishing does not rebuild after commits made with the workflow token.
4. Open the Actions tab, choose **Sync and deploy portfolio**, select **Run workflow**, select main and run it. Authorize Actions if the repository requires it.
5. Wait for the build and deploy jobs to finish, then open https://mahbub-hasan-abid.github.io/portfolio/.

The workflow runs on a push to main, on demand, and approximately every 6 hours (at minute 17 UTC). Scheduled runs can be delayed by GitHub, and may be disabled for inactive public repositories; re-enable from Actions if needed. No separate paid server is needed. If permissions prevent committing updated snapshots, allow GitHub Actions write access in repository settings (subject to organization/branch protection rules). The workflow uses the built-in token, never a secret in browser JavaScript.

## What updates
- GitHub: all public owned repositories, project descriptions, stars and forks, grouped into the existing searchable directory. The handpicked featured project cards and links stay curated.
- ORCID: additional public works, deduplicated by DOI/title against the five manually verified publications. New work types and dates are labeled, and the research count reflects the listed works. If anonymous ORCID access is unavailable, register a free public API client at ORCID, obtain a /read-public token and add it as an Actions repository secret named `ORCID_READ_TOKEN` (Settings → Secrets and variables → Actions). Never commit the token. See https://info.orcid.org/what-is-orcid/services/public-api/ and https://info.orcid.org/ufaqs/how-do-i-get-read-public-access-token/.
- Codeforces: distinct accepted problem IDs and current/peak rating appear alongside the manually confirmed 900+ all-platform total. Other judge totals are not inferred.
- LinkedIn experience, certifications, featured projects and the downloadable PDF CV remain manual. The online resume collects new public research links and Codeforces figures.

Every source refreshes independently. A failed/unavailable API retains the previous committed snapshot. Invalid/empty responses do not erase the initial directory or publications. The Actions log reports source warnings. Static HTML is generated and published, so search engines can read the updated content without requiring browser API requests.

This does not modify the existing user-site repository. The sitemap URL is https://mahbub-hasan-abid.github.io/portfolio/sitemap.xml.

## Local verification
`python3 -m unittest discover -s tests -v` runs the offline fixture tests. `python3 scripts/sync.py` refreshes the HTML when outbound public APIs are available.
An actual first live sync and deployment must be verified in GitHub Actions after setup.

## Before publishing
Review all public information and verify research DOI/profile links. Education and current employment were confirmed by Mahbub Hasan in December 2026. Repository figures initially represent the December 2026 snapshot and are replaced on successful sync. The resume page is a public-facing adaptation (includes the supplied public contact number and school results). A refreshed two-page public PDF is included in assets; use the download button.

## Project and profile sources
- GitHub public repositories API, 24 Dec 2026: https://api.github.com/users/mahbub-hasan-abid/repos?per_page=100
- Public GitHub READMEs and profile: https://github.com/mahbub-hasan-abid
- Public LinkedIn search snapshots (may not reflect the latest changes): https://www.linkedin.com/in/mahbub-hasan-abid/
- Existing website: https://mahbub-hasan-abid.github.io/
- Programming profile: https://codeforces.com/profile/mahbub_hasan_abid
- Supplied CV and prior user-provided publication/profile details.
- Public directory includes all 40 observed public repositories, including the portfolio itself, practice repositories and one third-party fork. Private repositories are excluded. Unconfirmed project ownership, functionality, phone numbers, personal social links and credentials are not copied. Verify all links and current affiliation before publishing.
# portfolio

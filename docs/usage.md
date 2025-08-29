# Usage

Short Introduction on usage of this template

## TL;DR
1. Remove Template Artifacts
   1. Rename {{lambda-python-template.project-name}} in entire project
   2. Rename {{lambda-python-template.project-description}} in entire project
   3. Delete `/docs` folder
   4. Delete `README.md` template contents (everything below the `===` line)
   5. If not testing, remove `/.github` and `/tests`
2. Put Lambda code in `src/app.py`
   1. **KEEP**: `def handler(event, context)`
   2. Put your functions in there
   3. Add your packages using `poetry add pscyopg2-binary`
      1. if packages are complex, and require OS packages, add these to the Dockerfile too
   4. **DELETE** any unused dependencies using `poetry remove srsly`
3. Test it works locally using `docs/testing.md`
4. Amend Terraform code to include required permissions. These could be;
   1. IAM Roles
   2. S3 Buckets
   3. Lambda Triggers
5. Test your terraform using `terraform validate` and `terraform plan --out tfplan`

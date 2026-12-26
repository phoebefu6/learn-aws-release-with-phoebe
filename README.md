<!-- learn-with-phoebe hub banner -->
> ### 📚 Part of [**Learn with Phoebe**](https://phoebefu6.github.io/learn-with-phoebe/)
> The shelf of 264 free, hands-on courses on AI, data, and the craft around them. **[Browse every course ↗](https://phoebefu6.github.io/learn-with-phoebe/)**
<!-- /learn-with-phoebe hub banner -->

# Run It and Release It on AWS with Phoebe

Six sessions and one AWS lab for people who look after software that others use every day. Useful alarms, one tested package, careful
releases, changes by hand, repairs that run by themselves, and a live incident. A Python drill in each session. By Phoebe Fu.

- `index.html` - landing page and knowledge map
- `courses/01..06` - the sessions; session 6 has a 60-minute live incident
- `courses/aws-lab.html` - the lab guide, after session 6
- `starter/session-01..06` - the drills: `drill.py` to fill in, `test_drill.py`, `solution.py` and data. Standard library only
- `lab/` - a CloudFormation template, two versions of a small booking function and two scripts

Run a drill: `cd starter/session-01 && python3 -m unittest -v`. Run the tests against the worked answer:
`DRILL=solution python3 -m unittest -v`.

Brackenhall Clinics is constructed for teaching. Nothing here is medical or legal advice. AWS facts were read on AWS's own pages in
December 2026 and change often. The lab creates resources in your AWS account and probably costs less than $1: read the files in `lab/`
first, and remove everything when you finish. Its programs were tested on one Mac with a stand-in for AWS. The lab has not been run on
a real AWS account yet. This is not an AWS product.

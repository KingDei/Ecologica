# CRM Foundations Lab

AI-assisted portfolio prototype prepared December 26, 2026 to practice CRM concepts transferable from prior CRM work. All data is fictional and uses @example.test. This lab is local Python/SQLite/JavaScript software, **not a Salesforce implementation, Salesforce certification, actual Trailhead completion, or additional professional experience**.

## Try it

From this folder with Python 3.10+ (standard library only):

```sh
python -m unittest -v
python app.py --db crm.sqlite3
```

Open http://127.0.0.1:8771 in a browser. Create a fictional lead (default example), then use its ID to convert it into an account, contact, and opportunity. Retry the same conversion to see the unchanged record. Create another lead with a unique fictional email at the same company. Advance an opportunity through Proposal, Negotiation and Closed Won. Verify the pipeline snapshot; try an invalid stage jump or duplicate email. Stop the server with Ctrl-C. Use a new database path to reset.

## Data model

| Local entity | Transferable Salesforce concept (not a Salesforce schema) |
|---|---|
| lead | Lead: prospect information and conversion status |
| account | Account: company or organization |
| contact | Contact: person associated with an Account |
| opportunity | Opportunity: a sales deal, amount and stage |

The demo requires exactly one opportunity per converted lead; Salesforce offers more flexible conversion options and configuration. Account names are reused case-insensitively in this demo; emails are normalized, required and unique among leads. Contact reuse is only allowed within the same account. The lab conversion runs in one SQLite transaction with an immediate lock, sets the lead status and creates related records atomically. Repeated conversion with identical amount returns the existing opportunity. Invalid amounts, duplicate emails and forbidden stage changes produce clear HTTP errors. The stage workflow is illustrative, not an actual Salesforce sales process. Amounts use integer USD cents.

## Endpoints
- GET / : local HTML/JS user interface
- GET /health
- POST /api/leads : name, company, email
- POST /api/leads/{id}/convert : amount_cents
- PATCH /api/opportunities/{id} : stage
- GET /api/overview : records and stage counts/amounts, open pipeline amount and won amount

Example reporting query in local SQLite:

```sql
SELECT stage, COUNT(*) AS deals, SUM(amount_cents) AS total_cents
FROM opportunity
GROUP BY stage;
```

Conceptual SOQL learning example, **not run on Salesforce** (standard Salesforce field names, different data model/currency semantics):

```sql
SELECT StageName, COUNT(Id), SUM(Amount)
FROM Opportunity
GROUP BY StageName
```

## Next steps on official Salesforce Trailhead (learning roadmap, not completed)

1. [Salesforce CRM Basics](https://trailhead.salesforce.com/content/learn/modules/lex_implementation_basics/lex_implementation_basics_welcome): identify standard CRM objects and record lifecycle.
2. [Data Modeling](https://trailhead.salesforce.com/content/learn/modules/data_modeling): practice objects, fields and relationships.
3. [Create and Convert Leads](https://trailhead.salesforce.com/content/learn/modules/leads_opportunities_lightning_experience/create-and-convert-leads-lightning): reproduce the prospect lifecycle in an authorized Trailhead Playground using fictional data.
4. [SQL to SOQL](https://trailhead.salesforce.com/content/learn/modules/database_basics_dotnet/sql_to_soql): compare local report with Salesforce's object query model.
5. [Apex Basics & Database](https://trailhead.salesforce.com/content/learn/modules/apex_database): learn Salesforce server-side logic and DML.

## Evidence and limitations

Ten automated tests cover real loopback HTTP, entry page, validation and duplicates, transactional conversion, repeat safety, account reuse, rollback, stages, pipeline math, restart and foreign keys. CI: [CRM Foundations](https://github.com/KingDei/Ecologica/actions/workflows/crm-foundations.yml?query=branch%3Aportfolio%2Fcrm-foundations-lab). Passing CI is evidence only of local test execution; browser interactions are described for manual review, not automated.

This example has no Salesforce org access, Apex execution, Salesforce APIs, Flow, security/permission implementation, auth, tenant isolation, deployment, production migration or privacy review. It binds to loopback only; do not expose it to the internet or enter real customer data. The workflow was AI-assisted and should be studied and executed by the applicant before interview.

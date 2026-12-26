# DevPilot MCP Server

Technical guide  •  Aakanti Ujwal Kumar  •  December 2026  •  Project snapshot 6c440bb

DevPilot lets an AI assistant inspect a GitHub repository through 12 Python tools. A developer can ask what changed, inspect a specific Python file and review which tools took the longest, all from the same Copilot session.

![The VS Code configuration shows a running DevPilot process. The local user path is hidden.](screenshots/mcp-server.png)

### Where to start

| Objective | Guide sections |
| --- | --- |
| Understand a request | 02  Architecture and data flow |
| Run the server | 03  Local setup    /    04  Copilot    /    05  Docker |
| Use the tools | 06  Tool reference    /    07  Reporting    /    08  Scoring |
| Check results | 09  Code review    /    10  Database    /    11  Tests |
| Present or debug a run | 12  Demo walkthrough    /    13  Troubleshooting |

[Open the GitHub repository](https://github.com/Ujwal-2222/DevPilot-MCP-Server)

## 02 · How a request travels

FastMCP exposes Python functions to the Model Context Protocol (MCP) client. VS Code starts the Python process and exchanges messages over standard input and output. The local setup requires no HTTP port for the MCP server.

```mermaid
flowchart TD
    A["VS Code · GitHub Copilot"] <-->|"MCP over stdio"| B["FastMCP server"]
    B --> C["Registered tools"]
    C --> D["Repository services"]
    D --> E["Shared GitHub client"]
    E -->|"HTTPS"| F["GitHub REST API"]
    D --> G["Health scoring and Python AST analysis"]
    C -->|"Execution metadata"| H["Execution logger"]
    H -->|"SQLAlchemy and PyMySQL"| I[("MySQL")]
    C --> J["Analytics service"]
    J -->|"Aggregate queries"| I
```

### What happens during a report

1. The client calls generate_repository_report with owner and repo. The intelligence service requests the repository overview first. If that request fails, resolve access before retrying.

2. The service uses asyncio.gather to collect structure, health, languages, commits, contributors, issues and pull requests concurrently. These calls can generate several GitHub requests.

3. Section failures are recorded by exception type. A cancelled task propagates cancellation. Successful sections feed a structured report that Copilot can summarize.

4. The execution logger records timing and outcome in MySQL. The analytics tool later groups records by tool. The arrows above show the main dependencies. Responses return through the MCP session.

## 03 · Install on Windows

Use PowerShell from the repository root. The recorded environment used Python 3.14.2, Git, VS Code and MySQL 8.0.46. For a separate container database, follow section 05 instead of initializing local MySQL.

### 1   Get the code and create a virtual environment

```powershell
git clone https://github.com/Ujwal-2222/DevPilot-MCP-Server.git
Set-Location DevPilot-MCP-Server
py -3.14 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip install -r requirements-dev.txt
```

Skip the first two lines if the project is already open. Set $py again in each new PowerShell session. The commands use the virtual environment directly.

### 2   Configure local access

Start MySQL. Review database/database_setup.sql in Workbench. For a fresh installation, use an administrator connection for database and user creation. Save the generated password privately. If the account already exists, verify its grants before rerunning setup.

```powershell
if (-not (Test-Path .env)) { New-Item -ItemType File .env }
code .env
```

In the editor, set these six keys. Supply a GitHub token with read access to the target repositories and the password of the dedicated MySQL account. Preserve any existing values.

```dotenv
GITHUB_TOKEN=
DB_HOST=localhost
DB_PORT=3306
DB_NAME=devpilot_db
DB_USER=devpilot_user
DB_PASSWORD=
```

### 3   Check the connection and create missing tables

```powershell
& $py -m app.database
@'
from app.database import Base, engine
from app.models import ToolExecution
Base.metadata.create_all(engine)
'@ | & $py -
```

Confirm devpilot_db and the intended user. Creating missing tables does not migrate an existing schema.

## 04 · Connect GitHub Copilot

Open the project root in VS Code. Use the same Python interpreter that passed the database check. These steps describe the workspace configuration used for this project.

### Find the executable

```powershell
(Resolve-Path .\.venv\Scripts\python.exe).Path
code .mcp.json
```

In the editor, use the resolved absolute path with forward slashes. If a configuration exists, merge only the devpilot entry into mcpServers. Keep tokens and database passwords in the local environment.

```json
{
  "mcpServers": {
    "devpilot": {
      "type": "stdio",
      "command": "C:/path/to/DevPilot-MCP-Server/.venv/Scripts/python.exe",
      "args": ["-m", "app.server"],
      "tools": ["*"]
    }
  }
}
```

### Start the session

Sign in to Copilot, choose an available model and send a greeting. Open the Command Palette with Ctrl+Shift+P, run MCP: List Servers and select devpilot. Review the launch command before approving it. Check for Running and open the MCP: devpilot output channel.

### Verify the three connections separately

| Copilot request | What to verify |
| --- | --- |
| Run DevPilot health_check. | Expand the tool call. Confirm status healthy and server DevPilot. |
| Run get_repository_info for microsoft/vscode. | Confirm the repository name and default branch. This exercises GitHub authentication. |
| Run get_execution_analytics. | Check for the previous calls in the local database. If the list is empty, check the logger and database separately. |

Before committing, run git check-ignore .env .env.docker .mcp.json. Confirm each local configuration path is ignored.

## 05 · Run with Docker Compose

This route uses a containerized Python application and MySQL 8.4. Docker Desktop must be running. Start in the project root. Use section 03 for the host-side Python environment if you plan to run the Docker test client.

### Configure the two environment files

Keep GITHUB_TOKEN in .env. Add the following two entries to .env.docker in your editor and fill them with distinct private values. Do not commit either file.

```dotenv
DOCKER_ROOT_PASSWORD=
DOCKER_DB_PASSWORD=
```

### Validate, build and start MySQL

```powershell
$dc = @("compose", "--env-file", ".env", "--env-file", ".env.docker")
docker @dc config --quiet
docker @dc build devpilot
docker @dc up -d mysql
docker @dc ps
```

Wait for mysql to show Healthy. Compose sets DB_HOST to mysql and uses port 3306 on the internal network. This database is separate from the Windows MySQL instance.

### Initialize the table and run the client

```powershell
docker @dc run --rm -T devpilot python -m app.database
@'
from app.database import Base, engine
from app.models import ToolExecution
Base.metadata.create_all(engine)
'@ | docker @dc run --rm -T devpilot python -
& $py -m tests.docker_client
```

The client starts a one-off server with --no-deps and -T. Keep MySQL running throughout the session. Inspect the final failed count. The historical container screenshot predates the addition of the twelfth tool.

### Stop without removing the stored records

```powershell
docker @dc down
```

The named volume devpilot_mysql_data persists between runs. Changing a password in the environment file alone does not change an existing MySQL account. Back up data before any volume maintenance.

## 06 · All 12 MCP tools

The table gives representative arguments from the integration client. “Repository” means two string fields, owner and repo. Limits are example values. Inspect the runtime schema below for the exact required fields, bounds and defaults in your checkout.

| Tool | Example inputs | Use the result to |
| --- | --- | --- |
| health_check | None | Check the server name, status and version. |
| get_repository_info | Repository | Read the description, stars, forks, branch and combined issue and PR count. |
| get_repository_structure | Repository | List root files and directories. Check the truncation indicator. |
| get_repository_languages | Repository | Compare language shares by bytes. |
| get_recent_commits | Repository, limit 5 | Inspect recent commit IDs, authors, dates and messages. |
| get_contributors | Repository, limit 5 | Rank contributors by contributions. |
| get_open_issues | Repository, limit 3 | Review open issues after filtering out pull requests. |
| get_pull_requests | Repository, state all, limit 3 | Inspect authors, branches, review requests, drafts and merge status. |
| get_repository_health | Repository | Explain the grade and score breakdown. |
| analyze_code_quality | Repository, file_path | Locate Python syntax and maintainability findings by function and line. |
| generate_repository_report | Repository | Summarize repository activity and identify missing sections. |
| get_execution_analytics | None | Compare call counts, success rates and durations in MySQL. |

### Read the registered input schemas in PowerShell

```powershell
@'
import asyncio, json
from app.server import mcp
for tool in asyncio.run(mcp.list_tools()):
    print(tool.name, json.dumps(tool.inputSchema, indent=2))
'@ | & $py -
```

## 07 · Generate a repository report

Ask Copilot for a summary, or use the Python service to produce a repeatable Markdown file. The MCP tool returns structured data. The following PowerShell block explicitly writes the report to disk.

```powershell
@'
import asyncio
from pathlib import Path
from app.services.intelligence_service import IntelligenceService
from app.utils.markdown_generator import MarkdownReportGenerator

owner, repo = "Ujwal-2222", "DevPilot-MCP-Server"
service = IntelligenceService()
report = asyncio.run(service.generate_repository_report(owner, repo))
folder = Path("reports")
folder.mkdir(exist_ok=True)
path = folder / f"{repo}_report.md"
path.write_text(MarkdownReportGenerator.generate(report), encoding="utf-8")
print(report["report_status"], report["unavailable_sections"])
print(path.resolve())
'@ | & $py -
```

This replaces the report at the same path. Open the file in VS Code and use Ctrl+Shift+V to preview it. Change owner and repo together for another repository.

### Read the status before drawing conclusions

| Field | Interpretation |
| --- | --- |
| report_status | Check whether the run completed with all sections available. |
| unavailable_sections | Maps failed lookups to exception types. An empty issue list is inconclusive if the issues lookup failed. |
| executive_summary | Includes primary language, health score, stars, forks, contributor and activity indicators. |
| recommendations | Review suggested changes against the actual project and contribution policy. |

### How much does the report include?

The report requests five recent commits, five contributors, five open issues and five open pull requests. The structure section describes the root directory. Use the individual tools for a larger sample. Never treat the sample length as the repository total.

## 08 · Interpret the health score

The health scorer adds seven indicators to produce a score out of 100. The following example uses the recorded December 2026 snapshot of DevPilot. A new run can return different values.

| Indicator | Points available | Example |
| --- | --- | --- |
| README detected | 20 | 20 |
| License detected | 10 | 0 |
| Tests detected | 20 | 20 |
| CI detected | 15 | 15 |
| Contribution guide detected | 5 | 0 |
| Contributors | 10 | 4 |
| Recent activity | 20 | 20 |
| Total | 100 | 79  /  B  /  Good |

### How the variable scores work

Contributors earn 0 points for none, 4 for one, 7 for two to four and 10 for five or more. The health check needs only the first five contributors to assign this score.

Activity earns 20 points within 7 days of the last commit, 15 at 8–30 days, 10 at 31–90 days, 5 at 91–180 days and 0 beyond 180 days.

| Range | Grade | Assessment |
| --- | --- | --- |
| 90–100 | A+ | Excellent |
| 80–89 | A | Very Good |
| 70–79 | B | Good |
| 60–69 | C | Moderate |
| 40–59 | D | Needs Improvement |
| 0–39 | F | Limited Indicators |

A score is a starting point for review. A detected test folder earns points even if the tests fail. Inspect the latest CI run, read the tests and check the license terms separately.

## 09 · Review Python code

DevPilot reads a Python file and analyzes its abstract syntax tree (AST). It identifies functions and classes, records line numbers and applies four maintainability checks. The example below comes from app/utils/health_scorer.py.

![Reformatted analyzer output for HealthScorer.calculate_score, starting at line 4.](screenshots/code-quality.png)

| Rule | Trigger | How to investigate |
| --- | --- | --- |
| Missing docstring | No function docstring | Document inputs, outputs and edge cases. |
| Long function | Over 50 lines | Separate independent responsibilities. |
| Too many parameters | Over 5 parameters | Group inputs that belong together. |
| High branching complexity | Over 10 branches | Inspect decision paths and boundary cases. |

### Example Copilot request

Use DevPilot analyze_code_quality on Ujwal-2222/DevPilot-MCP-Server, file_path app/utils/health_scorer.py. Explain the highest-severity finding and suggest one refactoring that preserves the scoring rules.

Branch counts include conditionals, loops, exception handlers, Boolean operations and match cases. Review each finding in context. Syntax validity alone does not establish correctness.

## 10 · Track tool executions

The ToolExecution model maps to tool_executions. Each logged call adds one row. Query the database used by the active server. Running a local query against Windows MySQL will not show calls logged in the Compose volume.

| Column | Storage | Purpose |
| --- | --- | --- |
| id | Integer | Auto-increment primary key. |
| tool_name | String(100) | Indexed name of the invoked function. |
| repository | String(255) | Optional owner/repo for repository tools. |
| status | String(20) | Outcome recorded by the logger. |
| execution_time_ms | Float | Elapsed time in milliseconds. |
| error_message | Text | Optional error detail. |
| executed_at | DateTime | Indexed UTC time without a timezone suffix. |

### Compare tool usage in MySQL Workbench

```sql
USE devpilot_db;
SELECT tool_name, COUNT(*) AS calls,
       ROUND(AVG(execution_time_ms), 2) AS avg_ms,
       ROUND(100 * AVG(status = 'success'), 2) AS success_pct
FROM tool_executions
WHERE tool_name NOT IN
    ('demo_tool', 'demo_failure', 'get_execution_analytics')
GROUP BY tool_name
ORDER BY calls DESC, tool_name;
```

The analytics service excludes both demo functions and its own calls. This explains why an unrestricted count of 12 rows could correspond to 10 analyzed executions after the two demo calls are excluded.

### Read timings in context

One recorded sample had 10 successful calls across 10 tools. Its mean was 942.23 ms, with repository health at 3,030.73 ms. Each tool ran once. Repeat comparable requests and examine variation before making a performance claim.

Execution history can identify private repository names. Review access and retention before sharing logs or database exports.

## 11 · Verify a build

The recorded Windows run passed 40 pytest tests in 4.37 seconds. The separate stdio client reported 12 successful tool calls and zero failures. Commands below use the virtual environment from section 03.

### Run the automated suite and live client

```powershell
& $py -m pytest -q
& $py -m tests.test_client
```

The live client starts app.server, initializes an MCP session, lists tools and calls each test case. It checks result.isError and prints a summary. Inspect Failed explicitly. The script does not assert the correctness of every returned field.

### Reproduce the scoped coverage measurement

```powershell
& $py -m pytest --cov=app.services.github_client `
    --cov=app.utils.code_analyzer --cov=app.utils.health_scorer `
    --cov-report=term-missing
```

| Measured module | Statements | Missed | Coverage |
| --- | --- | --- | --- |
| github_client.py | 35 | 0 | 100% |
| code_analyzer.py | 52 | 3 | 94% |
| health_scorer.py | 62 | 6 | 90% |
| Combined | 149 | 9 | 94% |

The earlier coverage run measured these three modules. It does not measure the server, database, reporting or every service. Do not present 94% as repository-wide coverage.

### Checks to add next

Test a report with one failed section and verify that it remains visibly unavailable. Check each grade boundary and verify that pulling only issues never returns a pull request. Add a test for analytics exclusions and for an empty execution table.

[Inspect the GitHub Actions workflow](https://github.com/Ujwal-2222/DevPilot-MCP-Server/blob/main/.github/workflows/ci.yml)

[Check the latest workflow run](https://github.com/Ujwal-2222/DevPilot-MCP-Server/actions)

## 12 · Demonstrate DevPilot

For a live demonstration, open Copilot Chat in the project and check the active model. Show the actual tool call alongside the answer. Use a public repository so viewers can verify the results.

![Reformatted Copilot result for microsoft/vscode. Counts reflect the recorded run.](screenshots/copilot-analysis.png)

| Time | Action | What to point out |
| --- | --- | --- |
| 00:00–00:20 | Call health_check. | Show the server name and version. |
| 00:20–00:50 | Call get_repository_info for microsoft/vscode. | Explain the combined count of open issues and pull requests. |
| 00:50–01:20 | Generate a report for DevPilot. | Check unavailable sections before explaining the score. |
| 01:20–01:45 | Analyze health_scorer.py. | Discuss one concrete finding and its trade-offs. |
| 01:45–02:00 | Call get_execution_analytics. | Show that calls were logged and compare elapsed times. |

For an offline demonstration, open docs/demo.html with docs/screenshots alongside it. Use the arrow keys. Two panels include cropped screenshots and six present recorded data or workflow summaries. The slideshow does not query GitHub.

## 13 · Troubleshoot a session

Start with the first failed check. Moving through the layers in order helps separate a Copilot session problem from a GitHub or MySQL failure.

| Symptom | Next action |
| --- | --- |
| Model unavailable or session runtime missing | Sign in to Copilot, select an available model and send a message. Then start DevPilot in the same session. |
| Server exits during initialization | Check the MCP output channel. Confirm the interpreter path and working directory, then run the import check below. |
| Server appears idle in a terminal | A stdio server waits for a client. Stop the manual process with Ctrl+C and use the integration client. |
| Health succeeds but repository calls return 401 | Check the credential used by the running process. Replace a rejected token privately and restart DevPilot. |
| Access denied or quota exhausted | Check repository access and remaining API quota. Wait until the reset if the quota is exhausted. |
| MySQL error 1045 | Check host, user and password together. Local and container credentials can differ. |
| No execution history | Verify the table exists in the active database and check logger warnings. Remember the analytics exclusions. |
| Windows output encoding error | Run the client with Python UTF-8 mode enabled using the command below. |

### PowerShell diagnostics

```powershell
& $py -c "from app.server import mcp; print('Server imported')"
& $py -m app.database
& $py -X utf8 -m tests.test_client
```

Keep secrets out of prompts, logs, shell history and screenshots. Revoke exposed tokens. Inspect staged filenames with git diff --cached --name-only before pushing changes.

### Implementation references

[Report orchestration and failure handling](https://github.com/Ujwal-2222/DevPilot-MCP-Server/blob/main/app/services/intelligence_service.py)

[Health score calculation](https://github.com/Ujwal-2222/DevPilot-MCP-Server/blob/main/app/utils/health_scorer.py)

[MCP integration cases](https://github.com/Ujwal-2222/DevPilot-MCP-Server/blob/main/tests/test_client.py)

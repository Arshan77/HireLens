from typing import Dict, List

# Master Skill Taxonomy Dictionary
# Maps Canonical Skill Name -> List of Aliases (lowercase for matching)
# ponytail: curated alias list, not an ontology. Add entries as real JDs demand them.
SKILL_TAXONOMY: Dict[str, List[str]] = {
    # Programming Languages
    "Python": ["python", "python3", "py"],
    "Java": ["java", "jdk", "j2ee"],
    "JavaScript": ["javascript", "js", "ecmascript"],
    "TypeScript": ["typescript", "ts"],
    "C": ["c"],  # Case-sensitive, standalone only
    "C++": ["c++", "cpp", "cplusplus"],
    "C#": ["c#", "csharp", "c-sharp"],
    "Go": ["go", "golang"],
    "Rust": ["rust", "rustlang"],
    "PHP": ["php", "php7", "php8"],
    "Kotlin": ["kotlin"],
    "Swift": ["swift"],
    "Scala": ["scala"],
    "Ruby": ["ruby"],
    "Perl": ["perl"],
    "Dart": ["dart"],
    "Elixir": ["elixir"],
    "MATLAB": ["matlab"],
    "Bash": ["bash", "shell scripting", "shell script"],
    "PowerShell": ["powershell"],
    "Solidity": ["solidity"],
    "Objective-C": ["objective-c", "objc"],
    "Assembly": ["assembly language", "x86 assembly"],
    "VBA": ["vba"],
    "Lua": ["lua"],
    "Haskell": ["haskell"],
    "R": ["r language", "r programming", "rstudio"],

    # Frontend
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "react.js", "reactjs"],
    "Angular": ["angular", "angularjs", "angular.js"],
    "Vue": ["vue", "vue.js", "vuejs"],
    "Next.js": ["next.js", "nextjs"],
    "Tailwind CSS": ["tailwind", "tailwindcss", "tailwind css"],
    "Svelte": ["svelte", "sveltekit"],
    "Redux": ["redux", "redux toolkit"],
    "React Native": ["react native"],
    "Flutter": ["flutter"],
    "Bootstrap": ["bootstrap"],
    "Sass": ["sass", "scss"],
    "Material UI": ["material ui", "material-ui", "mui"],
    "Webpack": ["webpack"],
    "Vite": ["vite"],
    "jQuery": ["jquery"],
    "Accessibility": ["wcag", "web accessibility", "a11y"],
    "Responsive Design": ["responsive design", "responsive web design"],
    "Framer Motion": ["framer motion"],
    "Storybook": ["storybook"],
    "Three.js": ["three.js", "threejs"],

    # Backend
    "Node.js": ["node.js", "nodejs", "node"],
    "Express.js": ["express", "express.js", "expressjs"],
    "FastAPI": ["fastapi", "fast api"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Spring Boot": ["spring boot", "springboot", "spring"],
    "REST API": ["rest api", "restful api", "rest", "restful", "rest apis"],
    "GraphQL": ["graphql"],
    ".NET": [".net", "asp.net", "asp.net core", ".net core", "dotnet"],
    "NestJS": ["nestjs", "nest.js"],
    "Koa": ["koa", "koa.js"],
    "Ruby on Rails": ["ruby on rails", "rails"],
    "Laravel": ["laravel"],
    "gRPC": ["grpc"],
    "Microservices": ["microservices", "microservice architecture"],
    "Celery": ["celery"],
    "WebSockets": ["websocket", "websockets", "socket.io", "socketio"],
    "OAuth": ["oauth", "oauth2", "oauth 2.0"],
    "JWT": ["jwt", "json web token"],
    "Apache Kafka": ["kafka", "apache kafka"],
    "RabbitMQ": ["rabbitmq"],
    "Pydantic": ["pydantic"],
    "Serverless": ["serverless"],

    # Databases
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres", "pgsql"],
    "MongoDB": ["mongodb", "mongo"],
    "SQLite": ["sqlite", "sqlite3"],
    "Redis": ["redis"],
    "Oracle": ["oracle", "oracle db"],
    "MariaDB": ["mariadb"],
    "DynamoDB": ["dynamodb"],
    "Cassandra": ["cassandra"],
    "Elasticsearch": ["elasticsearch", "elastic search"],
    "Firebase": ["firebase", "firestore"],
    "Supabase": ["supabase"],
    "Prisma": ["prisma"],
    "Snowflake": ["snowflake"],
    "BigQuery": ["bigquery", "big query"],
    "Redshift": ["redshift", "amazon redshift"],
    "Neo4j": ["neo4j"],
    "DuckDB": ["duckdb"],
    "SQL Server": ["sql server", "mssql", "t-sql", "tsql"],
    "NoSQL": ["nosql"],
    "Database Design": ["database design", "schema design"],

    # DevOps / Cloud
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker", "docker container", "dockerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "GCP": ["gcp", "google cloud platform", "google cloud"],
    "CI/CD": ["ci/cd", "ci cd", "cicd", "continuous integration"],
    "Terraform": ["terraform"],
    "Ansible": ["ansible"],
    "Jenkins": ["jenkins"],
    "GitLab": ["gitlab", "gitlab ci"],
    "GitHub Actions": ["github actions"],
    "CircleCI": ["circleci", "circle ci"],
    "Docker Compose": ["docker compose", "docker-compose"],
    "Helm": ["helm"],
    "Prometheus": ["prometheus"],
    "Grafana": ["grafana"],
    "Datadog": ["datadog"],
    "Sentry": ["sentry"],
    "Nginx": ["nginx"],
    "AWS S3": ["aws s3", "s3 bucket", "s3 buckets", "amazon s3"],
    "Cloudflare": ["cloudflare", "cloudflare workers"],
    "DigitalOcean": ["digitalocean"],
    "Heroku": ["heroku"],
    "Vercel": ["vercel"],
    "Netlify": ["netlify"],
    "Infrastructure as Code": ["infrastructure as code", "iac"],
    "DevOps": ["devops"],

    # Data / AI
    "NumPy": ["numpy"],
    "Pandas": ["pandas"],
    "Matplotlib": ["matplotlib"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "TensorFlow": ["tensorflow", "tf"],
    "PyTorch": ["pytorch"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl"],
    "NLP": ["nlp", "natural language processing"],
    "SciPy": ["scipy"],
    "Seaborn": ["seaborn"],
    "Plotly": ["plotly"],
    "Jupyter": ["jupyter", "jupyter notebook", "google colab"],
    "Apache Spark": ["apache spark", "pyspark", "spark"],
    "Hadoop": ["hadoop"],
    "Airflow": ["airflow", "apache airflow"],
    "dbt": ["dbt"],
    "ETL": ["etl", "etl pipelines"],
    "Data Visualization": ["data visualization", "data visualisation"],
    "Statistics": ["statistics", "statistical analysis"],
    "A/B Testing": ["a/b testing", "ab testing"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "microsoft excel", "ms excel", "advanced excel"],
    "OpenCV": ["opencv"],
    "Hugging Face": ["hugging face", "huggingface"],
    "LangChain": ["langchain"],
    "LLM": ["llm", "llms", "large language model", "large language models"],
    "Generative AI": ["generative ai", "genai", "gen ai"],
    "Computer Vision": ["computer vision"],
    "MLOps": ["mlops"],
    "XGBoost": ["xgboost"],
    "Keras": ["keras"],
    "Prompt Engineering": ["prompt engineering"],

    # Tools, Testing & Methodologies
    "Linux": ["linux", "unix", "ubuntu"],
    "Agile": ["agile", "scrum"],
    "Jira": ["jira"],
    "Postman": ["postman"],
    "Confluence": ["confluence"],
    "Notion": ["notion"],
    "Figma": ["figma"],
    "Slack": ["slack"],
    "Trello": ["trello"],
    "VS Code": ["vs code", "visual studio code"],
    "IntelliJ": ["intellij"],
    "Swagger": ["swagger", "openapi", "open api"],
    "Selenium": ["selenium"],
    "Cypress": ["cypress", "cypress.io"],
    "Playwright": ["playwright"],
    "Jest": ["jest"],
    "Pytest": ["pytest"],
    "JUnit": ["junit"],
    "Test Automation": ["test automation", "automated testing", "unit testing", "integration testing"],
    "TDD": ["tdd", "test-driven development", "test driven development"],
    "Kanban": ["kanban"],
    "SDLC": ["sdlc", "software development lifecycle", "software development life cycle"],
    "System Design": ["system design", "distributed systems"],
    "Data Structures": ["data structures", "algorithms", "data structures and algorithms", "dsa"],
    "OOP": ["oop", "object-oriented programming", "object oriented programming"],
    "Design Patterns": ["design patterns"],
    "Debugging": ["debugging"],
    "Code Review": ["code review", "code reviews"],
    "Technical Documentation": ["technical documentation"],
    "WordPress": ["wordpress"],
}

def get_taxonomy_map() -> Dict[str, List[str]]:
    """Return the raw taxonomy dictionary."""
    return SKILL_TAXONOMY

def get_alias_to_canonical_map() -> Dict[str, str]:
    """Build a reverse lookup map from alias -> canonical skill name."""
    mapping: Dict[str, str] = {}
    for canonical, aliases in SKILL_TAXONOMY.items():
        for alias in aliases:
            mapping[alias.lower()] = canonical
    return mapping

def normalize_skill_name(raw_name: str) -> str:
    """Normalize raw skill string to canonical name, else title-case it."""
    cleaned = raw_name.strip().lower()
    mapping = get_alias_to_canonical_map()
    return mapping.get(cleaned, raw_name.strip().title())

# Canonical Skill Category Mapping (every taxonomy key must appear here)
SKILL_CATEGORIES: Dict[str, str] = {
    # Programming Languages
    "Python": "language", "Java": "language", "JavaScript": "language", "TypeScript": "language",
    "C": "language", "C++": "language", "C#": "language", "Go": "language", "Rust": "language",
    "PHP": "language", "Kotlin": "language", "Swift": "language", "Scala": "language",
    "Ruby": "language", "Perl": "language", "Dart": "language", "Elixir": "language",
    "MATLAB": "language", "Bash": "language", "PowerShell": "language", "Solidity": "language",
    "Objective-C": "language", "Assembly": "language", "VBA": "language", "Lua": "language",
    "Haskell": "language", "R": "language",

    # Frontend
    "HTML": "frontend", "CSS": "frontend", "React": "frontend", "Angular": "frontend",
    "Vue": "frontend", "Next.js": "frontend", "Tailwind CSS": "frontend", "Svelte": "frontend",
    "Redux": "frontend", "React Native": "frontend", "Flutter": "frontend", "Bootstrap": "frontend",
    "Sass": "frontend", "Material UI": "frontend", "Webpack": "frontend", "Vite": "frontend",
    "jQuery": "frontend", "Accessibility": "frontend", "Responsive Design": "frontend",
    "Framer Motion": "frontend", "Storybook": "frontend", "Three.js": "frontend",

    # Backend
    "Node.js": "backend", "Express.js": "backend", "FastAPI": "backend", "Flask": "backend",
    "Django": "backend", "Spring Boot": "backend", "REST API": "backend", "GraphQL": "backend",
    ".NET": "backend", "NestJS": "backend", "Koa": "backend", "Ruby on Rails": "backend",
    "Laravel": "backend", "gRPC": "backend", "Microservices": "backend", "Celery": "backend",
    "WebSockets": "backend", "OAuth": "backend", "JWT": "backend", "Apache Kafka": "backend",
    "RabbitMQ": "backend", "Pydantic": "backend", "Serverless": "backend",

    # Databases
    "SQL": "database", "MySQL": "database", "PostgreSQL": "database", "MongoDB": "database",
    "SQLite": "database", "Redis": "database", "Oracle": "database", "MariaDB": "database",
    "DynamoDB": "database", "Cassandra": "database", "Elasticsearch": "database",
    "Firebase": "database", "Supabase": "database", "Prisma": "database", "Snowflake": "database",
    "BigQuery": "database", "Redshift": "database", "Neo4j": "database", "DuckDB": "database",
    "SQL Server": "database", "NoSQL": "database", "Database Design": "database",

    # DevOps / Cloud
    "Git": "devops", "GitHub": "devops", "Docker": "devops", "Kubernetes": "devops",
    "AWS": "devops", "Azure": "devops", "GCP": "devops", "CI/CD": "devops",
    "Terraform": "devops", "Ansible": "devops", "Jenkins": "devops", "GitLab": "devops",
    "GitHub Actions": "devops", "CircleCI": "devops", "Docker Compose": "devops",
    "Helm": "devops", "Prometheus": "devops", "Grafana": "devops", "Datadog": "devops",
    "Sentry": "devops", "Nginx": "devops", "AWS S3": "devops", "Cloudflare": "devops",
    "DigitalOcean": "devops", "Heroku": "devops", "Vercel": "devops", "Netlify": "devops",
    "Infrastructure as Code": "devops", "DevOps": "devops",

    # Data / AI
    "NumPy": "data_ai", "Pandas": "data_ai", "Matplotlib": "data_ai", "scikit-learn": "data_ai",
    "TensorFlow": "data_ai", "PyTorch": "data_ai", "Machine Learning": "data_ai",
    "Deep Learning": "data_ai", "NLP": "data_ai", "SciPy": "data_ai", "Seaborn": "data_ai",
    "Plotly": "data_ai", "Jupyter": "data_ai", "Apache Spark": "data_ai", "Hadoop": "data_ai",
    "Airflow": "data_ai", "dbt": "data_ai", "ETL": "data_ai", "Data Visualization": "data_ai",
    "Statistics": "data_ai", "A/B Testing": "data_ai", "Power BI": "data_ai", "Tableau": "data_ai",
    "Excel": "data_ai", "OpenCV": "data_ai", "Hugging Face": "data_ai", "LangChain": "data_ai",
    "LLM": "data_ai", "Generative AI": "data_ai", "Computer Vision": "data_ai",
    "MLOps": "data_ai", "XGBoost": "data_ai", "Keras": "data_ai", "Prompt Engineering": "data_ai",

    # Tools & Methodologies
    "Linux": "tool", "Agile": "tool", "Jira": "tool", "Postman": "tool", "Confluence": "tool",
    "Notion": "tool", "Figma": "tool", "Slack": "tool", "Trello": "tool", "VS Code": "tool",
    "IntelliJ": "tool", "Swagger": "tool", "Selenium": "tool", "Cypress": "tool",
    "Playwright": "tool", "Jest": "tool", "Pytest": "tool", "JUnit": "tool",
    "Test Automation": "tool", "TDD": "tool", "Kanban": "tool", "SDLC": "tool",
    "System Design": "tool", "Data Structures": "tool", "OOP": "tool", "Design Patterns": "tool",
    "Debugging": "tool", "Code Review": "tool", "Technical Documentation": "tool",
    "WordPress": "tool",
}

def get_skill_category(skill_name: str) -> str:
    """
    Lookup domain category for a skill.
    Normalizes alias to canonical name first.
    Defaults to 'technical' if unknown.
    """
    canonical = normalize_skill_name(skill_name)
    return SKILL_CATEGORIES.get(canonical, "technical")

"""Shared icon-pack code for setup_icons.py and pick_icons.py. Works offline only.

An icon pack is one JSON file in assets/packs/:
  {"pack": "azure", "title": "...", "packages": [...], "icons": {"<Name>": {"svg": "...", "dark": "..."?}}}

generic.json and lucide.json ship with the skill. azure.json, aws.json and gcp.json are built by
setup_icons.py from the zip files you download yourself from each vendor's official icon page;
they are never committed (see .gitignore and tools/check_local.py).
"""
import json, pathlib, re

PACKS_DIR = pathlib.Path(__file__).resolve().parent.parent / "assets" / "packs"
VENDOR_PACKS = ("azure", "aws", "gcp")
BUNDLED_PACKS = ("generic", "lucide")

# Paths inside each vendor's official zip. Matched anywhere in the member path, so a top folder
# (or a zip inside the zip) doesn't matter. Only these SVGs are packed; PDFs, PPTX and PNGs are not.
VENDOR_RE = {
    "azure": re.compile(r"(?:^|/)Icons/[^/]+/\d+\s*-icon-service-(?P<name>.+)\.svg$"),
    "aws": re.compile(r"(?:^|/)Architecture-Service-Icons_[^/]+/[^/]+/64/Arch_(?P<name>.+)_64\.svg$"
                      r"|(?:^|/)Architecture-Group-Icons_[^/]+/(?P<group>.+)_32\.svg$"
                      r"|(?:^|/)Resource-Icons_[^/]+/Res_General-Icons/Res_48_Light/Res_(?P<general>.+)_48_Light\.svg$"),
    "gcp": re.compile(r"(?:^|/)(?:Unique|Category) Icons/(?P<name>[^/]+)/SVG/[^/]+\.svg$"),
}
TITLES = {"azure": "Azure Public Service Icons", "aws": "AWS Architecture Icons",
          "gcp": "Google Cloud product icons", "generic": "generic glyphs", "lucide": "Lucide"}

AWS_ALIASES = {
    "s3": "Amazon-Simple-Storage-Service", "glacier": "Amazon-Simple-Storage-Service-Glacier",
    "sqs": "Amazon-Simple-Queue-Service", "sns": "Amazon-Simple-Notification-Service",
    "ses": "Amazon-Simple-Email-Service", "ecs": "Amazon-Elastic-Container-Service",
    "eks": "Amazon-Elastic-Kubernetes-Service", "ecr": "Amazon-Elastic-Container-Registry",
    "elb": "Elastic-Load-Balancing", "alb": "Elastic-Load-Balancing", "nlb": "Elastic-Load-Balancing",
    "iam": "AWS-Identity-and-Access-Management", "kms": "AWS-Key-Management-Service",
    "msk": "Amazon-Managed-Streaming-for-Apache-Kafka", "opensearch": "Amazon-OpenSearch-Service",
    "vpc": "Virtual-private-cloud-VPC",
}
# Icon folder -> products, from Google's guide on cloud.google.com/icons; its bare "SQL" row is left out so gcp/sql is Cloud SQL
GCP_PRODUCTS = {
    "Agents": "AI Applications & Agents, AI Testing agent, Automotive AI agent, Code Documentation agent, "
              "Deep Research agent, Food ordering AI agent, Idea Generation agent, Customer Engagement Suite, "
              "Conversational Agents, Agent Assist, Conversational Insights, Contact Center as a Service",
    "AI _ Machine Learning": "AI and Machine Learning, Advanced Agent Modeling, AI Hub, AI Platform, "
              "AI Platform Unified, AutoML, AutoML Natural Language, AutoML Tables, AutoML Translation, "
              "AutoML Video Intelligence, AutoML Vision, Cloud GPU, Cloud Healthcare API, Cloud Natural Language API, "
              "Cloud Optimization AI, Cloud Optimization AI FleetRouting API, Cloud TPU, Cloud Translation API, "
              "Cloud Vision API, Data Labeling, Dialogflow ES, Document AI, Genomics, Healthcare NLP API, "
              "Media Translation API, Recommendations AI, Speech to Text, Tensorflow Enterprise, Text To Speech, "
              "Visual Inspection AI",
    "Collaboration": "Google Workspace",
    "Compute": "Batch, Container Optimized OS, GCE Systems Management, Migrate To Virtual Machines, "
               "OS Config Management, OS Inventory Management, OS Patch Management, VMware Engine",
    "Containers": "Backup for GKE, Knative serving, Migrate To Containers",
    "Data Analytics": "Analytics Hub, BigLake, Cloud Composer, Cloud Data Fusion, Data Catalog, Data Layers, "
                      "Data Loss Prevention API, Dataflow, Dataplex, Datapol, Dataprep, Dataproc, Dataproc Metastore, "
                      "Datashare, Datastream, Pub/Sub",
    "Databases": "Bare Metal Solution, Bigtable, Database Center, Database Migration Service, Datastore, Firestore, "
                 "Memorystore",
    "Developer Tools": "Cloud Code, Cloud Deployment Manager, Cloud Scheduler, Cloud Shell, Cloud Tasks, "
                       "Cloud Workstations, Runtime Config, Service Catalog, Tools For Powershell",
    "DevOps": "Artifact Registry, Cloud Build, Cloud Deploy, Container Registry",
    "Hybrid & Multicloud": "Hybrid and Multicloud",
    "Integration Services": "Advanced API Security, API Analytics, Application Integration, Cloud API Gateway, "
                            "Cloud APIs, Cloud Endpoints, Connectors, Developer Portal, Eventarc, Workflows",
    "Management Tools": "Carbon Footprint, Producer Portal",
    "Maps & Geospatial": "Maps and Geospatial, Earth Engine, Google Earth, Google Maps Platform",
    "Marketplace": "Google Cloud Marketplace",
    "Migration": "Migrate For Compute Engine, Transfer Appliance",
    "Networking": "Cloud Armor, Cloud CDN, Cloud DNS, Cloud Domains, Cloud Firewall Rules, Cloud IDS, "
                  "Cloud Interconnect, Cloud Load Balancing, Load Balancer, Cloud NAT, Cloud Network, Cloud Router, "
                  "Cloud VPN, Connectivity Test, Data Transfer, Network Connectivity Center, "
                  "Network Intelligence Center, Network Security, Network Tiers, Network Topology, Packet Mirroring, "
                  "Partner Interconnect, Premium Network Tier, Private Connectivity, Private Service Connect, Routes, "
                  "Service Mesh, Virtual Private Cloud, VPC",
    "Observability": "Cloud Audit Logs, Cloud Logging, Cloud Monitoring, Error Reporting, "
                     "Google Cloud Observability, Profiler, Trace",
    "Operations": "App Hub, Backup and DR, Capacity Planner, Performance Dashboard, Personalized Service Health",
    "Security Identity": "Security and Identity, Access Context Manager, Asset Inventory, Assured Workloads, "
                         "BeyondCorp, Binary Authorization, Certificate Authority Service, Certificate Manager, "
                         "Cloud Asset Inventory, Cloud External Key Manager, Cloud HSM, Cloud Security Scanner, "
                         "Identity and Access Management, IAM, Identity Aware Proxy, IAP, Identity Platform, "
                         "Key Access Justifications, Key Management Service, KMS, "
                         "Managed Service For Microsoft Active Directory, Phishing Protection, Policy Analyzer, "
                         "Recaptcha Enterprise, Risk Manager, Secret Manager, Security Key Enforcement, Web Risk, "
                         "Web Security Scanner, Workload Identity Federation",
    "Serverless Computing": "Serverless, App Engine, Cloud Functions, Cloud Run functions",
    "Storage": "Filestore, Google Cloud NetApp Volumes, Local SSD, Parallelstore, Storage Transfer Service",
    "Web & Mobile": "Web and Mobile",
    "Web3": "Blockchain Node Engine, Blockchain RPC",
    "AlloyDB": "AlloyDB Omni",
    "BigQuery": "BigQuery Functions, BigQuery Omni",
    "Cloud Spanner": "Spanner",
    "Cloud Storage": "GCS",
    "Compute Engine": "GCE",
    "Distributed Cloud": "Google Distributed Cloud",
    "GKE": "Google Kubernetes Engine, Kubernetes Engine",
    "Hyperdisk": "Persistent Disk",
    "Looker": "Looker Studio, Looker Studio Pro",
    "Security Operations": "Google Security Operations, SecOps",
    "Threat Intelligence": "Google Threat Intelligence",
}
AZURE_ALIASES = {
    "webapp": "App-Services", "functions": "Function-Apps", "azurefunctions": "Function-Apps",
    "aks": "Kubernetes-Services", "vm": "Virtual-Machine", "vmss": "VM-Scale-Sets",
    "containerapp": "Container-Apps-Environments", "containerapps": "Container-Apps-Environments",
    "acr": "Container-Registries", "aci": "Container-Instances", "staticwebapp": "Static-Apps",
    "staticwebapps": "Static-Apps", "frontdoor": "Front-Door-and-CDN-Profiles",
    "appgateway": "Application-Gateways", "lb": "Load-Balancers", "vnet": "Virtual-Networks",
    "nsg": "Network-Security-Groups", "waf": "Web-Application-Firewall-Policies(WAF)", "dns": "DNS-Zones",
    "expressroute": "ExpressRoute-Circuits", "trafficmanager": "Traffic-Manager-Profiles",
    "vpngateway": "Virtual-Network-Gateways", "storage": "Storage-Accounts", "blob": "Storage-Accounts",
    "blobstorage": "Storage-Accounts", "cosmos": "Azure-Cosmos-DB", "redis": "Azure-Managed-Redis",
    "managedredis": "Azure-Managed-Redis", "postgres": "Azure-Database-PostgreSQL-Server",
    "postgresql": "Azure-Database-PostgreSQL-Server", "mysql": "Azure-Database-MySQL-Server",
    "eventgrid": "Event-Grid-Topics", "apim": "API-Management-Services", "apimanagement": "API-Management-Services",
    "foundry": "AI-Foundry", "aisearch": "Cognitive-Search", "search": "Cognitive-Search",
    "appinsights": "Application-Insights", "loganalytics": "Log-Analytics-Workspaces",
    "datafactory": "Data-Factories", "synapse": "Azure-Synapse-Analytics", "resourcegroup": "Resource-Groups",
    "rg": "Resource-Groups", "managedidentity": "Managed-Identities",
}

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def looks_svg(b): return b.lstrip()[:200].lstrip().startswith((b"<svg", b"<?xml", b"<!DOC"))

def white_fill(b):
    """True only when the mark is white overall: at least one white paint and no
    non-white paint anywhere (a white detail on a colored logo is not a white logo)."""
    if not looks_svg(b): return False
    s = b.decode("utf-8", "ignore")
    paints = re.findall(r'(?:fill|stroke|stop-color)[=:]\s*"?([#a-zA-Z][^";\s>]*)', s)
    white = colored = False
    for p in paints:
        p = p.strip().lower()
        if p in ("none", "transparent", "currentcolor") or p.startswith("url("):
            continue
        if re.fullmatch(r"#f{3}(f{3})?|white", p): white = True
        else: colored = True
    return white and not colored

def load(pack, packs_dir=PACKS_DIR):
    """The pack's icons as {name: {"svg": ..., "dark": ...}}, or None when the pack isn't there."""
    p = pathlib.Path(packs_dir) / f"{pack}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))["icons"]

def _names(icons): return ", ".join(sorted(icons, key=str.lower))

class Miss(Exception):
    """Not found. The message says why and lists the names that would work."""

def _need(pack, packs_dir):
    icons = load(pack, packs_dir)
    if icons is None:
        raise Miss(f"the {TITLES[pack]} pack isn't installed. Download the official zip and run "
                   f"scripts/setup_icons.py on it (see README).")
    return icons

def azure(query, packs_dir=PACKS_DIR):
    """Exact match on the package's names or a short form, with the Azure-/Microsoft- prefix and a
    plural s optional. A partial match could ship the wrong service's icon, so a miss lists names."""
    icons = _need("azure", packs_dir)
    index = {norm(k): k for k in sorted(icons)}
    q = norm(AZURE_ALIASES.get(norm(query), query))
    short = lambda s: re.sub(r"^(azure|microsoft)|s$", "", s)
    hit = index.get(q) or next((v for k, v in index.items() if short(k) == short(q)), None)
    if hit:
        return icons[hit]
    raise Miss(f"{query!r} is not a name in the Azure pack. Names: {_names(icons)}")

def aws(query, packs_dir=PACKS_DIR):
    """Exact match on the package's names or an acronym, with the AWS-/Amazon- prefix optional."""
    icons = _need("aws", packs_dir)
    index = {norm(k): k for k in sorted(icons)}
    q = norm(AWS_ALIASES.get(norm(query), query))
    hit = index.get(q) or next((v for k, v in index.items() if re.sub(r"^(aws|amazon)", "", k) == q), None)
    if hit:
        return icons[hit]
    raise Miss(f"{query!r} is not a name in the AWS pack. Names: {_names(icons)}")

def gcp(query, packs_dir=PACKS_DIR):
    """Exact match on a product or icon name, with the Cloud/Google prefix optional. Most products
    share their category's icon."""
    icons = _need("gcp", packs_dir)
    index = {norm(k): k for k in icons}
    products = {p: icon for icon, names in GCP_PRODUCTS.items() for p in names.split(", ")}
    targets = {k: k for k in index} | {norm(p): norm(icon) for p, icon in products.items()}
    q = norm(query)
    key = targets.get(q) or next((v for k, v in targets.items() if re.sub(r"^(google|cloud)+", "", k) == q), None)
    if key in index:
        return icons[index[key]]
    raise Miss(f"{query!r} is not a product or icon name in the Google Cloud pack. "
               f"Names: {_names(set(icons) | set(products))}")

def bundled(pack, query):
    icons = load(pack) or {}           # bundled packs always come from the skill's own folder
    if query in icons:
        return icons[query]
    raise Miss(f"{query!r} is not in the bundled {TITLES[pack]} set. Names: {_names(icons)}")

def resolve(slug, packs_dir=PACKS_DIR):
    """(source, entry) for a slug. Raises Miss. Never touches the network."""
    m = re.fullmatch(r"(azure|aws|gcp|lucide|generic)/(.+)", slug, re.IGNORECASE)
    if m:
        pack, q = m.group(1).lower(), m.group(2)
        if pack in BUNDLED_PACKS:
            return pack, bundled(pack, q)
        return pack, {"azure": azure, "aws": aws, "gcp": gcp}[pack](q, packs_dir)
    if norm(slug) in ("azure", "microsoftazure"):
        return "azure", azure("Azure-A", packs_dir)
    if norm(slug) in ("aws", "amazonwebservices"):
        return "aws", aws("AWS-Cloud-logo", packs_dir)
    for pack in BUNDLED_PACKS:          # bare names: generic glyphs first, then Lucide
        icons = load(pack) or {}
        if slug in icons:
            return pack, icons[slug]
    raise Miss(f"{slug!r} is not a bundled name. Use azure/<Name>, aws/<Name>, gcp/<Product>, "
               f"generic/<name> or lucide/<icon>, or name=PATH for a local file.")

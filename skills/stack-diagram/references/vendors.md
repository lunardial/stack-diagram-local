# Vendor rules: Azure, AWS, Google Cloud

Each vendor's icons come from its own official package, built into a pack by `setup_icons.py`. A vendor's rules apply only inside that vendor's group, even when the diagram shows nothing else. Everything outside it, such as a user beside it or an edge that crosses into it, keeps the normal tiles, groups, edges and legend.

All three vendors offer their icons for architecture diagrams and documentation. Use each icon unmodified and only for the service it stands for.

## Azure

**Icons.** Pick them with `name:azure/<Name>` (e.g. `app:azure/app-service`, `azure:azure`, `vault:azure/key-vault`). The `Azure-` / `Microsoft-` prefix and a plural `s` are optional, and common short forms work: `aks`, `vm`, `vmss`, `vnet`, `nsg`, `waf`, `blob`, `storage`, `cosmos`, `redis`, `postgres`, `mysql`, `functions`, `frontdoor`, `appgateway`, `lb`, `dns`, `apim`, `aisearch`, `foundry`, `appinsights`, `loganalytics`, `acr`, `aci`, `containerapps`, `expressroute`, `vpngateway`, `eventgrid`, `datafactory`, `synapse`, `rg`, `managedidentity`. A miss prints every name in the pack. Microsoft Entra ID has a separate icon set that isn't in the pack: if the user gives you its official file, pass it as `name=PATH`.

**Microsoft's terms.** Microsoft allows these icons in architecture diagrams, training materials and documentation. Never crop, flip, rotate or reshape one, never use one to represent anything but the Microsoft service it stands for, and write the service's full name near the icon (`Azure SQL Database`, not `SQL`).

**Drawing.** Microsoft's own diagram style is deliberately not copied: icons go on the normal white tile, and edges and the legend stay as usual. Groups use the template's `group azure` for Azure (with `azure` as the label icon), plus `rg`, `region`, `vnet`, `subnet` or `zone`; a `vnet` or `subnet` label carries its icon (`vnet:azure/vnet`, `subnet:azure/subnet`).

- Draw the outer `group azure` labeled `Microsoft Azure`, with the `azure` mark, around everything that runs in Azure; the region is a second group inside its area, labeled with the region's name and no icon. If the user named no region, leave that group out; never write a placeholder.
- A VNet belongs to one region, so it goes inside the region.
- Global services like Front Door stay outside the region.
- App Service sits outside the VNet unless it runs in an App Service Environment. A PaaS service reached through a private endpoint can sit inside the VNet with `private endpoint` as its role.
- App Service or Functions with VNet integration: put a node `VNet integration` (`azure/subnet`, role `outbound`) in the integration subnet and run the path through it: app -> VNet integration -> each private endpoint -> its service. Never leave the subnet empty or stop the path there.
- Application Gateway runs in a subnet of its own in the VNet: draw it there, next to the subnet of what it serves.
- VNet peering works both ways: an arrowhead at each end.
- Widen a node whose full name would wrap (`left:<centerX-76>px; width:152px`).

## AWS

**Icons.** Pick them with `name:aws/<Name>` (e.g. `fn:aws/lambda`, `aws:aws`, `s3:aws/s3`). The `AWS-` / `Amazon-` prefix is optional, and common acronyms work: `s3`, `sqs`, `sns`, `ses`, `ecs`, `eks`, `ecr`, `elb`, `alb`, `nlb`, `iam`, `kms`, `msk`, `opensearch`, `vpc`, `glacier`. A miss prints every name in the pack.

**Drawing.** The AWS area follows AWS's own drawing rules.

- Service icons carry their own square and work on light and dark grounds, so use `tile bare`: a white tile only doubles the frame.
- People and generic nodes inside it use AWS's general icons (`user:aws/General-User`; also `General-Users`, `General-Client`, `General-Internet`, `General-Server`) in `tile bare res` with the template's `lt`/`dk` pair.
- Groups use the template's `group aws` for AWS Cloud (with `aws` as the label icon), plus `region`, `az`, `vpc`, `private` or `public`: square corners, outline only, label in ink, no vendor tint, and a 30px icon flush in the corner instead of the 14px one.
- Inside a VPC, show public and private subnets when you know or can safely infer the split (an internet-facing load balancer in public; app servers and databases in private). A flat VPC is the first thing AWS people notice.
- Edges inside it use one color and an open arrowhead: `<path class="aws" ... marker-end="url(#open)"/>`, `aws dash` for dev/deploy, plain `.el` labels, and no legend for them.
- Name nodes `Amazon S3` / `AWS Fargate`, not a bare `S3` / `Fargate`. A short form like `ALB` goes in the role line, under the full name (`Elastic Load Balancing`). Names may take two lines, but `Amazon` / `AWS` must stay on the first word's line: if it would wrap right after the prefix, widen that node (`left:<centerX-76>px; width:152px`).

## Google Cloud

**Icons.** Pick them with `name:gcp/<Product>` (e.g. `run:gcp/cloud-run`, `lb:gcp/load-balancing`, `memorystore:gcp/memorystore`). Only core products have their own icon (Cloud Run, Cloud SQL, Cloud Storage, BigQuery, GKE, Compute Engine, Vertex AI...). Every other product uses its category's icon, as Google's guide specifies: Cloud Load Balancing and Cloud CDN both get Networking; Memorystore and Firestore both get Databases. Write the product's name and the script picks the icon. The `Cloud` / `Google` prefix is optional, some short forms work (`vpc`, `iam`, `kms`, `iap`, `gce`, `gcs`), and a miss prints every name. `gcp/storage` is the Storage category; Cloud Storage is `gcp/cloud-storage`.

**No Google Cloud mark.** The packs hold product icons only, so a Google Cloud group keeps a text label (`Google Cloud`) with no icon. Never invent or imitate the mark.

**Drawing.** Google's own diagram style (solid blue panel, horizontal cards) is deliberately not copied: icons go on the normal white tile, and edges and the legend stay as usual. Groups use the template's `group gcp` for Google Cloud, plus `vpc`, `region`, `subnet` or `zone`.

- A VPC is global and a subnet is regional, so put the region inside the VPC, never the VPC inside a region.
- Global and serverless services (an external load balancer, Cloud Storage, Cloud Run) stay outside the VPC.
- Because icons are shared, always write the product's full name (`Cloud Load Balancing`, not `LB`), and widen a node whose name would wrap (`left:<centerX-76>px; width:152px`).

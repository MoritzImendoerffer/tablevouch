# Hosting

This page says what it takes to run the library as a service or as batch jobs on Google Cloud,
on AWS and on Hetzner, and which limits of those platforms the software must respect. The
requirements that follow from it are `REQ-HOST-*`, `REQ-API-*` and `REQ-STO-*` in
[`REQUIREMENTS.md`](REQUIREMENTS.md).

**The provider facts were read from the vendors' pages on 2026-12-02.** Prices are list prices
without tax and are approximate. They change; check the source before relying on one. Numbers
in square brackets refer to the sources at the end.

## 1. What is hosted

| Piece | What it is | Needs |
|---|---|---|
| The service container | the HTTP interface, the pipeline, the grid reader, the route policy | CPU only in the `cpu` image; a GPU in the `gpu` image when the models run in process |
| A model server (optional) | a container that serves the pixel reader over the OpenAI chat-completions protocol, for example vLLM's `vllm/vllm-openai` image [50][51] | one GPU |
| The store | a folder, or a bucket in S3-compatible object storage | none |

The reference combination was measured on one machine with an RTX 3090 (24 GB), capped at
250 W: three worker processes, each with its own copy of the models, used 22 GB of GPU memory
and parsed 2,470 pages an hour on documents with complex tables. No cloud GPU has been
measured yet. Gate 5 measures one.

## 2. Three layouts

| Layout | How it runs | Fits |
|---|---|---|
| **A. One machine** | Docker Compose: the service container and, if wanted, a model-server container share the machine's GPU | a Hetzner GPU server, any virtual machine with a GPU, a workstation |
| **B. A managed container that scales to zero** | one `gpu` container with the models in process; the platform starts it on a request and stops it when idle | Cloud Run on Google Cloud; on AWS, SageMaker asynchronous inference or Lambda Managed Instances |
| **C. Batch on virtual machines** | the `parse` command over a list in object storage; the platform creates and deletes the machines | Batch on Google Cloud, AWS Batch, spot machines |

**Since 2026-12-03 the service parses nothing itself** ([`REQUIREMENTS.md`](REQUIREMENTS.md),
section 3.12): it runs on a CPU, and workers on GPU machines take documents from it. The
layouts therefore apply to the workers. In layout A the service and a worker share one machine.
In layout B a worker runs as a Cloud Run job (a task may run 12 hours with a GPU). SageMaker
asynchronous inference and Lambda answer requests and cannot pull work, so they do not fit a
worker. In layout C the provider's batch service starts and deletes the worker machines
([`COSTS.md`](COSTS.md)). The rest of this section describes the earlier picture, in which the
service held the models.

Layout B allows only one container to hold the GPU: Cloud Run attaches the GPU to one
container of an instance, so a model server cannot sit beside the service there [1]. The
models then run in process, or the model server runs elsewhere and is reached by its address.
This is why version 1 supports both ways of running a reader (`REQ-HOST-05`).

## 3. The platforms

### Google Cloud

- **Cloud Run services** take one NVIDIA L4 (24 GB) per instance, with at least 4 vCPU and
  16 GiB of memory, and scale to zero [1]. A request may run for 60 minutes at most (5 by
  default) [3]. A container must be ready within 4 minutes [2]. An HTTP/1 request body is
  limited to 32 MiB [2]. The file system is memory and is lost when the instance stops; the
  container must listen on the port given in `$PORT` [4]. Google recommends loading models
  from Cloud Storage and keeping models in the image only below 10 GB [5]. L4 regions in
  Europe: europe-west1 and europe-west4 [1].
- **Cloud Run jobs** take the same GPUs; a task may run 12 hours with a GPU [2][6].
- **Compute Engine** `g2-standard-4` has one L4, 4 vCPU and 16 GB [8]. A spot machine gets up
  to 30 seconds before it is stopped [10].
- **GKE** and **Batch** run GPU containers on the same machines; Batch creates and deletes
  them per job [11][14][15].

### AWS

- **EC2:** G6 has an L4 (24 GB), G5 an A10G (24 GB), G4dn a T4 (16 GB), G6e an L40S (48 GB)
  [16][17][18][20]. A spot instance gets a two-minute notice [34].
- **ECS** runs GPU containers on EC2 instances, not on Fargate [20][21]. **EKS** and **AWS
  Batch** run them on the G families [23][24].
- **SageMaker asynchronous inference** takes a payload of up to 1 GB, processes for up to one
  hour, and scales to zero instances [25]. A real-time endpoint must answer within 60 seconds
  and takes about 6 MB [28], so it does not fit.
- **Lambda** has GPUs since 2026-11-18, for event functions on Lambda Managed Instances:
  container images up to 32 GB, 30 minutes per call (90 for asynchronous calls); the first
  calls after an idle time are refused for a few minutes [29][30][31][32].

### Hetzner

- **GPUs exist only as dedicated servers** of the GEX line. GEX45 has an RTX PRO 4000
  Blackwell SFF with 24 GB, for about €214 a month and a setup fee of €209, in Helsinki [36].
  The larger models have 96 GB per GPU [36]. Hetzner Cloud lists no GPU machine [38].
- **Object Storage** is S3-compatible, with endpoints of the form
  `fsn1.your-objectstorage.com` [39]. It does not support tagging, notifications, replication
  or copies between buckets [40].
- A dedicated server does not scale to zero. It fits layout A and a steady load.

### One GPU of the 24 GB class, by price

| Provider | Product | GPU | Scales to zero | Approximate price | Source |
|---|---|---|---|---|---|
| Hetzner | GEX45 (dedicated, monthly) | RTX PRO 4000 Blackwell SFF, 24 GB | no | €214 a month, about €0.29 an hour over a full month; setup €209 | [36] |
| Google Cloud | Compute Engine `g2-standard-4` | L4, 24 GB | no | about $0.71 an hour, about $0.42 as a spot machine (us-central1) | [8][9] |
| AWS | EC2 `g6.xlarge` | L4, 24 GB | no | about $0.80 an hour (us-east-1), about $1.01 (Frankfurt) | [17][35] |
| AWS | EC2 `g5.xlarge` | A10G, 24 GB | no | about $1.01 an hour, about $1.26 (Frankfurt) | [16][35] |
| Google Cloud | Cloud Run with an L4 | L4, 24 GB | yes | about $1.05 an hour while an instance runs (us-central1) | [1][7] |
| AWS | Lambda Managed Instances on `g6.xlarge` | L4, 24 GB | yes, as an option | the EC2 price plus about 10% | [29][33][35] |
| AWS | EC2 `g4dn.xlarge` | T4, 16 GB | no | about $0.53 an hour | [20][35] |

A price per page follows only from a measured rate: price per hour divided by pages per hour.
The one measured rate, 2,470 pages an hour, is for an RTX 3090 and for hard documents. An L4
is a slower card, and its rate is not measured. This page therefore gives no price per page.

## 4. What the software must respect

Each line names the limit it follows from and the requirement that covers it.

| # | Constraint | Follows from | Requirement |
|---|---|---|---|
| 1 | Offer "submit, ask for the status, fetch the result" beside the call that waits. | A Cloud Run request ends after 60 minutes at most [3]; a load balancer on AWS drops an idle connection after 60 seconds by default [53]. | `REQ-API-01`, `REQ-API-02` |
| 2 | Take the input as a key in object storage, not only as an upload. | Request bodies are limited to 32 MiB on Cloud Run [2]; the reference run held PDFs of 3,808 pages. | `REQ-API-01` |
| 3 | Make a batch resumable, with the document as the unit. | 12 hours per Cloud Run job task [2]; one hour on SageMaker asynchronous inference [25]; spot machines stop at short notice. | `REQ-RUN-02`, `REQ-RUN-04` |
| 4 | On a termination signal, stop within 10 seconds and lose nothing. | Cloud Run gives 10 seconds [4], a spot machine on Compute Engine up to 30 [10]. | `REQ-API-06` |
| 5 | Keep no state on the local disk; listen on `$PORT`. | Cloud Run's container contract [4]. | `REQ-API-04`, `REQ-HOST-03` |
| 6 | Keep the model weights out of the image, and be ready within 4 minutes. | Cloud Run's start-up limit [2]; Google's advice for models over 10 GB [5]; Docling's own GPU service image is already 11.4 GB [46]. | `REQ-HOST-02`, `REQ-HOST-08` |
| 7 | Do not need a second GPU container beside the service. | Cloud Run attaches the GPU to one container [1]. | `REQ-HOST-05` |
| 8 | Use only the common part of the S3 protocol, with a settable endpoint, region and keys. | Google's S3 interface lacks some calls (`UploadPartCopy`) and needs HMAC keys [42][43][44]; Hetzner lacks tagging, notifications and copies between buckets [40]. | `REQ-STO-01`, `REQ-HOST-06` |

**One limit the requirements do not solve.** The unit of work is a document. On long documents
with complex tables the reference run needed about 4.3 seconds per page and worker, so 60
minutes hold about 830 pages. A longer PDF does not fit a platform with a one-hour limit
(Cloud Run request, SageMaker asynchronous inference). Version 1 sends such a document to a
batch job (layout A or C). Resuming inside a document, by page ranges, is later work.

## 5. Object storage

One S3 client reaches all three providers. Google documents this with `boto3`, the endpoint
`https://storage.googleapis.com`, the region `auto` and HMAC keys [42]. Hetzner needs its
endpoint and keys [39]. The store adapter therefore uses only: put an object, get an object,
check that an object exists, list a prefix, delete an object. It writes each object in one
request (objects are a few megabytes at most), so it needs no multipart upload.

## 5a. Saving money, and the service's cap

How to pay for GPU time only while documents are parsed, per provider, is in
[`COSTS.md`](COSTS.md) (added 2026-12-03). Three facts read that day change the picture of
section 3:

- A Hetzner server is billed until it is cancelled, also when it is powered off. The GEX45 is
  also offered by the hour (€0.3429), but each order pays the setup fee of €209.
- On Google Cloud, a VM that shuts down from inside stops billing for CPU and GPU, but not for
  its disks. Google Batch deletes its VMs when a job ends.
- No provider's budget stops a spot worker automatically: Google's budgets only alert, its
  spend caps do not cover Compute Engine, and AWS budget actions stop only instances named in
  advance.

## 6. Before the service is built: look at docling-serve

Docling has its own service, `docling-serve`, under the MIT licence [46]. It already offers a
waiting call and a submit-poll-fetch call (`POST /v1/convert/file`, `/v1/convert/file/async`,
`GET /v1/status/poll/{task_id}`, `GET /v1/result/{task_id}`), several job engines, storage of
results in S3-compatible storage, and CPU and GPU images [46][47][48].

This library is a table stage for Docling. If docling-serve can load an outside table stage
and carry this library's records to the caller, the HTTP service of `REQ-API-*` shrinks to a
plug-in and a configuration. **Whether it can is not verified.** Milestone M5 starts by
checking it; the outcome decides whether the service is built or adopted
([`REQUIREMENTS.md`](REQUIREMENTS.md), section 7, question 8).

## 7. Sources

Read on 2026-12-02. Numbers follow the research notes; unused numbers are left out.

1. https://docs.cloud.google.com/run/docs/configuring/services/gpu
2. https://docs.cloud.google.com/run/quotas
3. https://docs.cloud.google.com/run/docs/configuring/request-timeout
4. https://docs.cloud.google.com/run/docs/container-contract
5. https://docs.cloud.google.com/run/docs/configuring/services/gpu-best-practices
6. https://docs.cloud.google.com/run/docs/configuring/jobs/gpu
7. https://cloud.google.com/run/pricing
8. https://docs.cloud.google.com/compute/docs/gpus
9. https://cloud.google.com/products/compute/pricing/accelerator-optimized
10. https://docs.cloud.google.com/compute/docs/instances/spot
11. https://docs.cloud.google.com/kubernetes-engine/docs/concepts/gpus
14. https://docs.cloud.google.com/batch/docs/create-run-job-gpus
15. https://docs.cloud.google.com/batch/docs/get-started
16. https://aws.amazon.com/ec2/instance-types/g5/
17. https://aws.amazon.com/ec2/instance-types/g6/
18. https://aws.amazon.com/ec2/instance-types/g6e/
20. https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-gpu.html
21. https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-tasks-services.html
23. https://docs.aws.amazon.com/eks/latest/userguide/ml-eks-optimized-ami.html
24. https://docs.aws.amazon.com/batch/latest/userguide/gpu-jobs.html
25. https://docs.aws.amazon.com/sagemaker/latest/dg/async-inference.html
28. https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_runtime_InvokeEndpoint.html
29. https://docs.aws.amazon.com/lambda/latest/dg/lambda-managed-instances-gpu.html
30. https://aws.amazon.com/blogs/aws/aws-lambda-now-supports-gpu-instances-for-event-functions-on-lambda-managed-instances/
31. https://docs.aws.amazon.com/lambda/latest/dg/lambda-managed-instances-scaling.html
32. https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html
33. https://aws.amazon.com/lambda/pricing/
34. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html
35. https://aws.amazon.com/ec2/pricing/on-demand/ (the price file published 2026-12-01)
36. https://www.hetzner.com/dedicated-rootserver/matrix-gpu/
38. https://www.hetzner.com/cloud/
39. https://docs.hetzner.com/storage/object-storage/overview/
40. https://docs.hetzner.com/storage/object-storage/supported-actions/
42. https://docs.cloud.google.com/storage/docs/aws-simple-migration
43. https://docs.cloud.google.com/storage/docs/migrating
44. https://docs.cloud.google.com/storage/docs/authentication/hmackeys
46. https://github.com/docling-project/docling-serve
47. https://github.com/docling-project/docling-serve/blob/main/docs/usage.md
48. https://github.com/docling-project/docling-serve/blob/main/docs/configuration.md
50. https://docs.vllm.ai/en/latest/deployment/docker.html
51. https://docs.vllm.ai/en/latest/features/multimodal_inputs.html
53. https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html

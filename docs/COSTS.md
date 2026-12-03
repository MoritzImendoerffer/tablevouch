# The cost guide

This page says how to run tablevouch so that you pay for GPU time only while documents are
parsed. It also says how far the service's own cap protects you, and where it cannot. The
requirements behind it are `REQ-WRK-*`, `REQ-COST-*` and `REQ-HOST-09` in
[`REQUIREMENTS.md`](REQUIREMENTS.md). The platforms themselves are described in
[`HOSTING.md`](HOSTING.md).

**The vendor facts were read from the vendors' pages on 2026-12-03.** Prices are list prices
without tax and change often; check the source before relying on one. Numbers in square
brackets refer to the sources at the end.

**Status: a plan.** No script on this page has run yet. The tested scripts come with milestone
M5, and Gate 5 runs one of them on a spot machine.

## 1. How the service and the workers fit together

```mermaid
flowchart LR
    OWNER[Owner: browser or script] -- SSH tunnel or VPN --> SVC
    SVC[Service, cpu image<br/>web page, API, queue, budget<br/>small machine, always on] <--> STORE[(Store<br/>folder or S3 bucket)]
    W1[Worker, gpu image<br/>spot machine] -- claim, heartbeat, results --> SVC
    W2[Worker, gpu image<br/>spot machine] -- claim, heartbeat, results --> SVC
```

- The **service** runs on a small machine without a GPU and stays on. It holds the queue, the
  web page and the budget.
- A **worker** is a GPU machine that you start. It asks the service for documents, parses them
  and sends back the results. After 15 minutes without work it exits, and its start-up script
  powers the machine off or deletes it.
- The service never starts or stops a machine. It holds no cloud credentials that could create
  one (`REQ-HOST-06`).

## 2. Where the money goes

| Cost | Size | Who controls it |
|---|---|---|
| GPU time while parsing | the main cost: 2,470 pages per hour on the one measured machine (an RTX 3090 with 3 parse processes, [`HOSTING.md`](HOSTING.md)); no cloud GPU is measured yet | the quote and the caps (`REQ-COST-03` to `06`) |
| GPU time while a worker waits | up to 15 minutes per worker after the last document, plus start-up and loading the models | the idle stop (`REQ-WRK-05`) |
| A machine that is powered off but not deleted | its disks on Google Cloud and AWS; **the whole server on Hetzner**, which bills until the server is cancelled [h2] | you: delete it, or let a batch service delete it |
| The service's machine | small and fixed | a setting, shown beside the estimate, not capped |
| Storage and traffic | a few megabytes per document; traffic between regions costs | keep store, weights and workers in one region |
| Outside model services | none: page images never leave your machines (`REQ-SEC-06`) | |

The service's estimate covers the first two lines. The others it cannot see (`REQ-COST-08`).

## 3. Eight rules that save the most

1. **Pay only while working.** Workers stop themselves, and the start-up script ends the
   machine (section 6). Look at the provider's console after a batch: no GPU machine should be
   left.
2. **Use spot machines for workers.** Both clouds state discounts of up to about 90% against
   on-demand prices [a5][g5]; the real discount varies by type, region and hour. An
   interruption costs only the document that was running: it goes back to the queue and is
   parsed again (`REQ-WRK-06`).
3. **Read the quote before you start, and set a batch cap.** Until your workers have measured
   their own rate, the quote uses the rate of the reference machine. A cap of about 1.5 times
   the quote leaves room for that error and still stops a batch that runs far over.
4. **Keep the service small and always on; switch the GPU on only for work.** The service needs
   no GPU (`REQ-HOST-11`).
5. **Never parse a document twice.** A PDF already stored with the same settings costs nothing
   (`REQ-BAT-02`). A change of readers or settings gives a new fingerprint and parses
   everything again. To try a new route policy, replay the stored readings instead: it needs
   no GPU (`REQ-RPL-01`).
6. **Keep the store, the model weights and the workers in one region.**
7. **Set the provider's budget alert** (section 5). The service's cap is an estimate; the bill
   is the truth, and it arrives hours later.
8. **Do not put very long PDFs on machines that are interrupted often.** At the reference rate
   of about 4.3 seconds per page and process, a PDF of 3,808 pages takes about 4.5 hours
   ([`HOSTING.md`](HOSTING.md), section 4). An interruption near its end loses those hours,
   because a document restarts from its first page. Parse such documents on an on-demand
   machine, or on Google Cloud with the 120-second notice (section 4.2).

## 4. Which machine, for which load

| Your load | Cheapest choice | Why |
|---|---|---|
| A workstation with a free GPU | the workstation, with Docker Compose (4.1) | electricity only |
| Batches now and then (hours a month) | spot machines on Google Cloud (4.2) or AWS (4.3), started per batch | no cost between batches |
| A GPU busy most of the month | a dedicated server at Hetzner (4.4) | a fixed price, no interruptions |

A price per page follows only from a measured rate. The GPUs of these offers (L4, RTX PRO 4000
Blackwell) have not been measured with tablevouch, so this page compares hours, not pages.

### 4.1 One machine with Docker Compose

`docker compose up` starts the service and one worker on the same machine. The service listens
on 127.0.0.1:8080 only (`REQ-HOST-10`). From your laptop, reach it through SSH:

```bash
ssh -L 8080:127.0.0.1:8080 you@your-server   # then open http://localhost:8080
```

On your own workstation, set the worker's price per hour to 0 and the estimate stays at 0.

### 4.2 Google Cloud

- **Workers on Spot VMs.** A `g2-standard-4` has one L4 with 24 GB; as a Spot VM it cost
  about $0.42 an hour in us-central1, against about $0.71 on demand ([`HOSTING.md`](HOSTING.md)).
  A Spot VM has no maximum run time unless you set one [g1].
- **Notice before an interruption:** best effort and up to 30 seconds by default [g1]. When
  you create the VM you can set the preemption notice to 120 seconds; Google recommends that
  for work that needs more than 30 seconds to stop [g1].
- **What a shutdown from inside does:** the VM stops and ends in `TERMINATED`. CPU and GPU are
  no longer billed, but **its disks are** [g2][g3]. The setting
  `instanceTerminationAction=DELETE` is documented for preemption and for run-time limits [g4];
  whether it also applies to a shutdown from inside is not documented. So delete stopped
  workers after a batch, or use Batch.
- **The simplest choice: Google Batch.** One Batch job with N tasks, each running one worker,
  with `provisioningModel: SPOT` and a GPU [g6]. Batch creates the VMs for the job and deletes
  them when the job ends [g7]: no machine and no disk is left behind.
- **Budgets only alert.** "Setting an alerts-only budget doesn't automatically cap Google
  Cloud … usage" [g8]. The newer spend caps pause only a few services, and Compute Engine is
  not among them [g9]. Google documents a pattern that removes the project's billing account
  when a budget is crossed; it warns that resources "might be irretrievably deleted" and that
  the pattern does not guarantee a limit [g10]. Use the alert by e-mail. Cost data typically
  arrives within a day [g9].

### 4.3 AWS

- **Workers on spot instances.** A `g6.xlarge` has one L4 with 24 GB; on demand it costs
  about $0.80 an hour in us-east-1 ([`HOSTING.md`](HOSTING.md)). The spot price varies.
- **Notice before an interruption:** 2 minutes [a1].
- **What a shutdown from inside does:** with `InstanceInitiatedShutdownBehavior=terminate`,
  a shutdown terminates the instance, and a terminated instance is not billed [a2][a3].
  `halt` does not count as a shutdown; use `shutdown -h now` [a2]. The documentation shows
  this for on-demand instances; for spot instances it says neither yes nor no. Use a
  **one-time** spot request: after a termination, a *persistent* request opens again and
  launches a new instance [a4]. Check that the root volume is deleted on termination.
- **The simplest choice: AWS Batch.** A managed compute environment of type Spot with GPU
  instance types and a minimum of 0 vCPUs: it removes instances, "down to the minimum vCPUs",
  when the work ends [a6]. Its optional scale-down delay keeps instances after their jobs; set
  it as short as allowed.
- **Budgets alert, and can stop only named instances.** A budget action can stop EC2 instances
  that you name by id [a7]. Spot workers get new ids each time, so this does not reach them.
  Budget data is updated up to three times a day, 8 to 12 hours apart [a8].

### 4.4 Hetzner

- **GPUs exist only as dedicated servers.** The GEX45 (RTX PRO 4000 Blackwell SFF, 24 GB) costs
  €214 a month or €0.3429 an hour, plus a one-time setup fee of €209 per order [h1].
- **A powered-off server is still billed** until it is cancelled [h2][h3]. A worker that stops
  itself saves nothing here. Keep the server while the GPU is busy, and cancel it when the work
  is done; the next order pays the setup fee again.
- **The setup fee decides.** €209 is about 500 hours of a $0.42 Spot VM at one dollar per euro.
  For a few batches a month, spot machines are cheaper. For weeks of steady work, the Hetzner
  server is cheaper and is never interrupted.
- **Server Auction:** used servers, billed hourly, without a setup fee [h4]. On 2026-12-03 at
  20:02 UTC it offered 5 servers with a GTX 1080 (8 GB, likely too small: the reference
  combination used 22 GB for 3 processes) and one with an RTX 6000 Ada (48 GB). The offer
  changes every minute.
- **Usage alerts** by e-mail exist in the Hetzner Console, "a convenience feature rather than a
  spending limit" [h2].
- The service itself fits a small Hetzner Cloud server without a GPU. Hetzner's Object Storage
  is S3-compatible ([`HOSTING.md`](HOSTING.md), section 3).

## 5. What the cap does and does not do

**It does:** refuse a batch whose quote is above the money left; hand out no further document
when the money left is below the next document's estimate; let running documents finish; and
state the possible overshoot (`REQ-COST-05` to `07`). With no work handed out, workers stop
after their idle time.

**It does not see:**

- a machine whose worker stopped reporting (shown as "no heartbeat": check the console);
- a machine that is powered off but not deleted (disks; on Hetzner the whole server);
- a machine you started by hand without a worker on it;
- storage, traffic, and the service's own machine (shown as a fixed cost);
- the difference between the price you set for a worker and the price you really pay.

**Therefore set the provider's budget alert**, at about the service's monthly cap. None of the
pages read on 2026-12-03 shows a budget that stops a spot worker automatically (section 4).
Other kinds of AWS budget action than stopping named instances were not checked.

## 6. The start-up script, in outline

The worker runs in a container without privileges, so it cannot power off its machine. The
machine's start-up script does that when the container exits. The outline, for a Linux machine
with Docker and the NVIDIA container toolkit:

```bash
#!/bin/sh
# Start-up script of a worker machine (an outline; the tested version comes with M5).
docker run --rm --gpus all \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -v /models:/models:ro \
  --env-file /etc/tablevouch/worker.env \
  tablevouch:gpu tablevouch worker
shutdown -h now   # not "halt": on AWS only a shutdown terminates the instance
```

The file `/etc/tablevouch/worker.env` holds the worker's three settings (`REQ-WRK-01`), so the
token never appears on a command line:

```bash
TABLEVOUCH_SERVICE_URL=http://10.0.0.2:8080
TABLEVOUCH_WORKER_TOKEN=<64 hex characters, e.g. from: openssl rand -hex 32>
TABLEVOUCH_WORKER_PRICE_PER_HOUR=0.42
```

- `TABLEVOUCH_SERVICE_URL` is the service's private address (`REQ-SEC-07`).
- `TABLEVOUCH_WORKER_PRICE_PER_HOUR` is what this machine costs. Set the spot price for a
  spot machine and the on-demand price otherwise; the estimate is only as good as this number.
- The machine needs no public address if it can pull the image and reach the service on the
  private network. Plain HTTP inside one provider's private network is accepted for version 1
  (`REQ-SEC-07`); across providers, use a WireGuard tunnel.

## 7. Before a large batch

- [ ] The quote is read, and the batch cap is set.
- [ ] The monthly cap fits what you are willing to pay this month.
- [ ] The provider's budget alert is set.
- [ ] Each worker's price setting matches its machine (spot or on demand).
- [ ] The store and the workers are in one region.
- [ ] After the batch: the provider's console shows no GPU machine left running, and on Google
      Cloud and AWS no disk of a stopped worker.

## 8. Sources

Read on 2026-12-03.

- [a1] https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html
- [a2] https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Using_ChangingInstanceInitiatedShutdownBehavior.html
- [a3] https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html
- [a4] https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances-request.html
- [a5] https://aws.amazon.com/ec2/spot/
- [a6] https://docs.aws.amazon.com/batch/latest/userguide/create-compute-environment-managed-ec2.html
- [a7] https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_budgets_SsmActionDefinition.html
- [a8] https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html
- [g1] https://docs.cloud.google.com/compute/docs/instances/spot
- [g2] https://docs.cloud.google.com/compute/docs/instances/stop-start-instance
- [g3] https://docs.cloud.google.com/compute/docs/instances/instance-life-cycle
- [g4] https://docs.cloud.google.com/compute/docs/instances/create-use-spot
- [g5] https://cloud.google.com/spot-vms/pricing
- [g6] https://docs.cloud.google.com/batch/docs/create-run-job-gpus
- [g7] https://docs.cloud.google.com/batch/docs/get-started
- [g8] https://docs.cloud.google.com/billing/docs/how-to/budgets
- [g9] https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps
- [g10] https://docs.cloud.google.com/billing/docs/how-to/disable-billing-with-notifications
- [h1] https://www.hetzner.com/dedicated-rootserver/matrix-gpu/
- [h2] https://docs.hetzner.com/cloud/billing/faq/
- [h3] https://docs.hetzner.com/general/billing-and-account-management/billing-at-hetzner/billing-system-hetzner/
- [h4] https://www.hetzner.com/_resources/app/data/app/live_data_sb.md (the Server Auction's
  live list, read at 20:02 UTC: "billed hourly up to that amount. No setup fee.")

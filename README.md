# ml-infra

## Summary

This project contains Kubernetes resources for serving ML.
* It currently supports training and serving the resnet-18 model using images built in this repository but could easily support other models.
* It's currently intended for deployment to minikube but this could easily be extended to any cluster

- **Serving**: a Deployment and Service, exposed through an nginx Ingress.
- **Training**: a Kubeflow Trainer `TrainingRuntime`, with a PersistentVolumeClaim that keeps the dataset, models and logs after a job finishes.

## Project layout

- `ml-chart/`: the Helm chart for the namespaces, serving and training resources
- `ml-chart/values.yaml`: the chart's settings (images, namespaces, replicas, training resources)
- `k8s/ingress.yaml`: the Ingress that routes `model-serving.ml` to the inference service
- `Taskfile.yml`: tasks for deploying and testing the setup

## Prerequisites

- [minikube](https://minikube.sigs.k8s.io/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [Helm](https://helm.sh/)
- [Task](https://taskfile.dev/)
- The `resnet-inference:local` and `resnet-training:local` images, built and loaded into minikube from the resnet project (see its README, "Loading the images")

Run `task` to list every available task with its description.

## Deploying

Start minikube and enable the ingress addon:

```sh
minikube start
task minikube-enable-addons
```

Install Kubeflow Trainer (version 2.3.0) into the `kubeflow-system` namespace. The chart needs its CRDs, so this has to come first:

```sh
task helm-deploy-torch-trainer
```

Install the chart as the release `ml`, then deploy the Ingress:

```sh
task helm-deploy-ml
task deploy-ingress
```

After changing the chart or its values, upgrade the release:

```sh
task helm-upgrade
```

## What the chart deploys

### Serving

In the `serving` namespace:

- A Deployment named `ml` with 2 replicas of `resnet-inference:local`. It sets `TORCH_HUB_DIR` to `src/torch_models/`.
- A ClusterIP Service named `ml` on port 80, forwarding to the container's port 8000.

The images are tagged `local`, so the cluster uses the images loaded into minikube and doesn't try to pull them.

### Training

In the `training` namespace:

- A PersistentVolumeClaim named `training-pvc`.
- The `resnet-torch` TrainingRuntime. It runs the `resnet-training` image on a single node, requests 1 CPU (limit 2) and 4Gi of memory by default, and mounts the PVC's `data`, `models` and `training_logs` subdirectories under `/app` in the training pod. It sets `fsGroup` to 1000 so the image's non-root user can write to the volume.

Training jobs are submitted from the resnet project (`task submit-training`), which uses this runtime.

### Storage

This repo also contains values for installing a `RustFS` chart in `rustfs/values.yaml`. `RustFS` is an S3 compatible storage system implemented in rust. It's used for storing model binary files after training and fetching those on startup for serving containers.

## Sending a request

The Ingress routes requests for the host `model-serving.ml` to the inference service. To send a prediction request through minikube:

```sh
IMG_URL=https://example.com/dog.jpg task send-local-request
```

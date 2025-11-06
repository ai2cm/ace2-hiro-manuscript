# submit ensemble inference runs for timesteps around the WA AR event of Feb 2023

import os
import tempfile
import uuid
from typing import Any, Dict

import beaker
import dacite
import fme
import yaml

IMAGE_NAME = "oliverwm/fme-a32988f8e"
TRAINED_MODEL_DATASET_ID = "01K8P2D1X0E0Q83FWFWAD31Q7V"
CHECKPOINT_NAME = "best_inference_ckpt.tar"
DATASET_CONFIG_FILENAME = "config.yaml"
DATASET_CONFIG_MOUNTPATH = "/configmount"
CLIM_FORCING_DATASET = "2024-09-04-era5-1deg-8layer-forcing-clim-1991-2020.zarr"

# Base configuration for inference
BASE_CONFIG = {
    "checkpoint_path": "/ckpt.tar",
    "n_forward_steps": 60,
    "data_writer": {
        "save_monthly_files": False,
        "save_prediction_files": False,
        "files": [
            {
                "label": "output_6hourly",
                "format": {"name": "zarr"},
                "names": ["PRATEsfc", "UGRD10m", "VGRD10m", "TMP2m"],
                "separate_ensemble_members": True,
            },
        ],
    },
    "experiment_dir": "/output",
    "forward_steps_in_memory": 12,
    "loader": {
        "dataset": {
            "data_path": "gs://vcm-ml-intermediate",
            "file_pattern": "2025-09-16-X-SHiELD-AMIP-1deg-8layer-11yr.zarr",
            "engine": "zarr",
        },
        "num_data_workers": 4,
        "start_indices": {
            "times": [  # 10 member ensemble
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
                "2023-02-06T06:00:00",
            ]
        },
    },
    "logging": {"project": "ace-hiro"},
}

# experiments defined by overlays which will overwrite the keys of the base config
EXPERIMENT_OVERLAYS = {
    "ace-ar2-2023-02-06T06Z": {},
    "ace-ar2-2023-02-06T00Z": {
        "loader": {
            "dataset": {
                "data_path": "gs://vcm-ml-intermediate",
                "file_pattern": "2025-09-16-X-SHiELD-AMIP-1deg-8layer-11yr.zarr",
                "engine": "zarr",
            },
            "num_data_workers": 4,
            "start_indices": {
                "times": [  # 10 member ensemble
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                    "2023-02-06T00:00:00",
                ]
            },
        },
    },
    "ace-ar2-2023-02-05T18Z": {
        "loader": {
            "dataset": {
                "data_path": "gs://vcm-ml-intermediate",
                "file_pattern": "2025-09-16-X-SHiELD-AMIP-1deg-8layer-11yr.zarr",
                "engine": "zarr",
            },
            "num_data_workers": 4,
            "start_indices": {
                "times": [  # 10 member ensemble
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                    "2023-02-05T18:00:00",
                ]
            },
        },
    },
}


def write_config_dataset(config: Dict[str, Any]):
    with tempfile.TemporaryDirectory() as temp_dir:
        filepath = os.path.join(temp_dir, DATASET_CONFIG_FILENAME)
        with open(filepath, "w") as f:
            yaml.safe_dump(config, f)
        dataset_name = "ace-inference-config-" + str(uuid.uuid4())[:8]
        dataset = client.dataset.create(dataset_name, filepath)
    return dataset


def get_experiment_spec(
    name: str,
    config: Dict[str, Any],
    image_name=IMAGE_NAME,
    trained_model_dataset_id=TRAINED_MODEL_DATASET_ID,
):
    """Given a dict representing the inference configuration, return a beaker experiment spec."""
    config_dataset = write_config_dataset(config)
    env_vars = [
        beaker.BeakerEnvVar(name="WANDB_API_KEY", secret="wandb-api-key"),
        beaker.BeakerEnvVar(name="WANDB_JOB_TYPE", value="inference"),
        beaker.BeakerEnvVar(name="WANDB_NAME", value=name),
        beaker.BeakerEnvVar(
            name="GOOGLE_APPLICATION_CREDENTIALS",
            value="/tmp/google_application_credentials.json",
        ),
    ]
    datasets = [
        beaker.BeakerDataMount(
            source=beaker.BeakerDataSource(beaker=config_dataset.id),
            mount_path=DATASET_CONFIG_MOUNTPATH,
        ),
        beaker.BeakerDataMount(
            mount_path="/ckpt.tar",
            source=beaker.BeakerDataSource(beaker=trained_model_dataset_id),
            sub_path=f"training_checkpoints/{CHECKPOINT_NAME}",
        ),
        beaker.BeakerDataMount(
            mount_path="/climate-default",
            source=beaker.BeakerDataSource(weka="climate-default"),
        ),
        beaker.BeakerDataMount(
            mount_path="/tmp/google_application_credentials.json",
            source=beaker.BeakerDataSource(secret="google-credentials"),
        ),
    ]
    spec = beaker.BeakerExperimentSpec(
        budget="ai2/climate",
        description="Eval for stochastic ACE ensemble around WA AR event.",
        tasks=[
            beaker.BeakerTaskSpec(
                name=name,
                image=beaker.BeakerImageSource(beaker=image_name),
                command=[
                    "python",
                    "-m",
                    "fme.ace.evaluator",
                    f"{DATASET_CONFIG_MOUNTPATH}/{DATASET_CONFIG_FILENAME}",
                ],
                result=beaker.BeakerResultSpec(path="/output"),
                resources=beaker.BeakerTaskResources(
                    gpu_count=1, shared_memory="50GiB"
                ),
                context=beaker.BeakerTaskContext(priority="high", preemptible=False),
                constraints=beaker.BeakerConstraints(
                    cluster=["ai2/jupiter", "ai2/ceres", "ai2/saturn", "ai2/titan"]
                ),
                env_vars=env_vars,
                datasets=datasets,
            )
        ],
    )
    return spec


if __name__ == "__main__":
    client = beaker.Beaker.from_env()

    print("Validating that configs have correct types.")
    for name, overlay in EXPERIMENT_OVERLAYS.items():
        config = {**BASE_CONFIG, **overlay}
        print(f"Validating config for experiment {name}.")
        print(f"Config that is being validated:\n{config}")
        dacite.from_dict(
            fme.ace.InferenceEvaluatorConfig, config, config=dacite.Config(strict=True)
        )
    print("All configs are valid. Starting experiment submission.")
    for name, overlay in EXPERIMENT_OVERLAYS.items():
        config = {**BASE_CONFIG, **overlay}
        print(f"Creating experiment {name}.")
        spec = get_experiment_spec(name, config)
        try:
            workload = client.experiment.create(
                spec=spec, name=name, workspace="ai2/ace"
            )
            print(
                f"Experiment {name} created. See https://beaker.org/ex/{workload.experiment.id}"
            )
        except beaker.exceptions.BeakerExperimentConflict:
            print(
                f"Failed to create experiment {name} because it already exists. "
                "Skipping experiment creation. If you want to submit this experiment, "
                "delete the existing experiment with the same name, or rename the new "
                "experiment."
            )

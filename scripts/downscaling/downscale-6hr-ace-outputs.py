"""
submission for downscaling single step 6h stochastic ACE outputs
with multiple initial conditions per event

saves to weka at /climate-default/2025-12-01-downscaling-ace-6hr-events/downscaled-outputs/EVENT_NAME/icXXXX
"""

import os
import tempfile
import uuid
from typing import Any, Dict
import copy

import beaker
import dacite
import fme
import yaml

from fme.downscaling.predict import DownscalerConfig

IMAGE_NAME = "annak/fme-c4788b1d4"   # image from branch that allows saving directly to weka
TRAINED_MODEL_DATASET_ID = "01K8XGEEAJRHN8JRZE4WXQRDVD"  # best histogram ckpt
CHECKPOINT_NAME = "best_histogram_tail.ckpt"
DATASET_CONFIG_FILENAME = "tmp_config.yaml"
DATASET_CONFIG_MOUNTPATH = "/configmount"

# Base configuration for inference
with open("downscale-6hr-ace-outputs-base-config.yaml") as f:
    BASE_CONFIG = yaml.safe_load(f)

# experiments defined by overlays which will overwrite the keys of the base config
EVENT_OVERLAYS = {
    "WA_AR_20230206": {
        "events": [
            {
                "name": "WA_AR_20230206",
                "date": "2023-02-06T06:00",
                "lat_extent": {
                    "start": 36,
                    "stop": 52
                },
                "lon_extent": {
                    "start": 228,
                    "stop": 244
                },
                "n_samples": 8,
                "save_generated_samples": True
            }
        ]
    },    
    "Phl_hurricane_20231027": {
        "events": [
            {
                "name": "Phl_hurricane_20231027",
                "date": "2023-10-27T00:00",
                "lat_extent": {
                    "start": 6,
                    "stop": 22
                },
                "lon_extent": {
                    "start": 120,
                    "stop": 136
                },
                "n_samples": 8,
                "save_generated_samples": True
            }
        ]
    },
    "WPacific_hurricane_landfall_china_20230510": {
        "events": [
            {
                "name": "WPacific_hurricane_landfall_china_20230510",
                "date": "2023-05-10T12:00",
                "lat_extent": {
                    "start": 7,
                    "stop": 23
                },
                "lon_extent": {
                    "start": 104,
                    "stop": 120
                },
                "n_samples": 8,
                "save_generated_samples": True
            }
        ]
    },
}
N_SAMPLES=8
N_ICS=16


def write_config_dataset(config: Dict[str, Any]):
    with tempfile.TemporaryDirectory() as temp_dir:
        filepath = os.path.join(temp_dir, DATASET_CONFIG_FILENAME)
        with open(filepath, "w") as f:
            yaml.safe_dump(config, f)
        dataset_name = "ace-downscaling-config-" + str(uuid.uuid4())[:8]
        dataset = client.dataset.create(dataset_name, filepath)
    return dataset


def update_config_fields(config, ic: int, event_name: str):
    _config = copy.deepcopy(config)
    _config["nonuploaded_output_dir"] = _config["nonuploaded_output_dir"].replace(
        "EVENT_NAME", event_name,
    ).replace("icXXXX", f"ic{str(ic).zfill(4)}")
    _config["data"]["coarse"][0]["data_path"] = _config["data"]["coarse"][0]["data_path"].replace(
        "EVENT_NAME", event_name)
           
    _config["data"]["coarse"][0]["file_pattern"] = _config["data"]["coarse"][0]["file_pattern"].replace(
        "icXXXX", f"ic{str(ic).zfill(4)}"
    )

    return _config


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
            mount_path="/checkpoints",
            source=beaker.BeakerDataSource(beaker=trained_model_dataset_id),
            sub_path=f"checkpoints",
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
        description="Eval for downscaling stochastic ACE ensemble around extreme precip events.",
        tasks=[
            beaker.BeakerTaskSpec(
                name=name,
                image=beaker.BeakerImageSource(beaker=image_name),
                command=[
                    "python",
                    "-m",
                    "fme.downscaling.predict",
                    f"{DATASET_CONFIG_MOUNTPATH}/{DATASET_CONFIG_FILENAME}",
                ],
                result=beaker.BeakerResultSpec(path="/results"),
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
    for ic in range(N_ICS):
        print("Validating that configs have correct types.")
        for name, overlay in EVENT_OVERLAYS.items():
            config = {**BASE_CONFIG, **overlay}
            tmp_config = update_config_fields(config, ic, name)
            print(f"Validating config for experiment {name}, IC {ic}.")
            print(f"Config that is being validated:\n{tmp_config}")
            dacite.from_dict(DownscalerConfig, tmp_config)

        print("All configs are valid. Starting experiment submission.")
        for name, overlay in EVENT_OVERLAYS.items():
            config = {**BASE_CONFIG, **overlay}
            tmp_config = update_config_fields(config, ic, name)

            experiment_name = f"pred-stoch-ace-6hr-{name}-ic{str(ic).zfill(4)}"
            print(f"Creating experiment {experiment_name}, IC {ic}.")
            spec = get_experiment_spec(experiment_name, tmp_config)
            try:
                workload = client.experiment.create(
                    spec=spec, name=experiment_name, workspace="ai2/ace"
                )
                print(
                    f"Experiment {experiment_name} created. See https://beaker.org/ex/{workload.experiment.id}"
                )
            except beaker.exceptions.BeakerExperimentConflict:
                print(
                    f"Failed to create experiment {experiment_name} because it already exists. "
                    "Skipping experiment creation. If you want to submit this experiment, "
                    "delete the existing experiment with the same name, or rename the new "
                    "experiment."
                )
"""Select the crossing setup (v1: rounds 1-4, v2: simplified) by name.

Returns a dict with the environment class and the scenario distributions, so
that the training and evaluation scripts can switch with one flag."""
from vessel_rl import scenarios_crossing as sc
from vessel_rl.env_crossing import GunnerusCrossingEnv, GunnerusCrossingEnvV2, GunnerusCrossingEnvV3, GunnerusCrossingEnvV4, GunnerusCrossingEnvV5

SETUPS = {
    "v1": dict(env=GunnerusCrossingEnv, train=sc.TRAIN_X, test_ale=sc.TEST_ALE,
               no_target=sc.TEST_NO_TARGET, epi_speeds=sc.EPI_SPEEDS),
    "v2": dict(env=GunnerusCrossingEnvV2, train=sc.TRAIN_V2, test_ale=sc.TEST_ALE_V2,
               no_target=sc.TEST_NO_TARGET_V2, epi_speeds=sc.EPI_SPEEDS_V2),
    "v3": dict(env=GunnerusCrossingEnvV3, train=sc.TRAIN_V2, test_ale=sc.TEST_ALE_V2,
               no_target=sc.TEST_NO_TARGET_V2, epi_speeds=sc.EPI_SPEEDS_V2),
    "v4": dict(env=GunnerusCrossingEnvV4, train=sc.TRAIN_V2, test_ale=sc.TEST_ALE_V2,
               no_target=sc.TEST_NO_TARGET_V2, epi_speeds=sc.EPI_SPEEDS_V2),
    "v5": dict(env=GunnerusCrossingEnvV5, train=sc.TRAIN_V2, test_ale=sc.TEST_ALE_V2,
               no_target=sc.TEST_NO_TARGET_V2, epi_speeds=sc.EPI_SPEEDS_V2),
}


def get_setup(name: str) -> dict:
    return SETUPS[name]

import os

from eessi.testsuite.common_config import (common_general_config, common_logging_config,
                                           get_sbatch_account, set_common_required_config)
from eessi.testsuite.constants import EXTRAS, FEATURES, DEVICE_TYPES, SCALES, GPU_VENDORS


# Site Configuration
site_configuration = {
    'systems': [
        {
            'name': 'sofia',
            'descr': 'VSC sofia',
            'hostnames': ['.*'],
            'modules_system': 'lmod',
            'partitions': [
                {
                    'name': 'zen5_dense',
                    'access': [f'-A {get_sbatch_account()} --partition=zen5_dense'],
                    'descr': '384-core Zen5 CPU partition',
                    'extras': {
                        EXTRAS.MEM_PER_NODE: 42008848,
                    },
                    'features': [
                        FEATURES.CPU,
                    ] + [x for x in SCALES if x not in ['8_nodes', '16_nodes']],
                },
                {
                    'name': 'zen4_h200',
                    'access': [f'-A {get_sbatch_account()} --partition=zen4_h200'],
                    'descr': '8-GPU H200 GPU partition',
                    'env_vars': [['EESSI_ACCELERATOR_TARGET_OVERRIDE', 'accel/nvidia/cc90']],
                    'extras': {
                        EXTRAS.MEM_PER_NODE: 33030426,
                        EXTRAS.GPU_VENDOR: GPU_VENDORS.NVIDIA,
                    },
                    'features': [
                        FEATURES.GPU,
                        '1_8_node', '1_4_node', '1_2_node', '1_node', '2_nodes',
                    ],
                    'devices': [
                        {
                            'type': DEVICE_TYPES.GPU,
                            'num_devices': 8,
                        }
                    ],
                },
            ],
        },
    ],
    'environments': [
        {
            'name': 'localenv',
        },
    ],
    'general': [
        {
            **common_general_config(),
            'topology_prefix': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'topology'),
        }
    ],
    'logging': common_logging_config(),
}

# Additional config options that are the same for all sofia partitions:
common_sofia_config = {
    'scheduler': 'slurm',
    'launcher': 'mpirun',
    'max_jobs': 10,
}

for system in site_configuration['systems']:
    for partition in system['partitions']:
        partition.update(common_sofia_config)
        # add localenv to each partition
        partition['environs'] = partition.get('environs', []) + ['localenv']

set_common_required_config(site_configuration, set_memory=False)

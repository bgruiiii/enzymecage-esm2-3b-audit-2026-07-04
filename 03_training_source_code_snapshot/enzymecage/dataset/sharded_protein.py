import json
import os
from collections.abc import Mapping

import torch


def _torch_load_trusted(path):
    try:
        return torch.load(path, map_location="cpu", weights_only=False)
    except TypeError:
        return torch.load(path, map_location="cpu")


class LazyShardMapping(Mapping):
    def __init__(self, manifest_path):
        self.manifest_path = manifest_path
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        self.uid_to_shard = manifest["uid_to_shard"]
        self.shard_dir = os.path.join(os.path.dirname(manifest_path), manifest["shard_dir"])
        self._cached_shard_name = None
        self._cached_shard_data = None

    def _load_shard(self, shard_name):
        if self._cached_shard_name != shard_name:
            shard_path = os.path.join(self.shard_dir, shard_name)
            self._cached_shard_data = _torch_load_trusted(shard_path)
            self._cached_shard_name = shard_name
        return self._cached_shard_data

    def __getitem__(self, key):
        shard_name = self.uid_to_shard[key]
        shard_data = self._load_shard(shard_name)
        return shard_data[key]

    def __iter__(self):
        return iter(self.uid_to_shard)

    def __len__(self):
        return len(self.uid_to_shard)

    def keys(self):
        return self.uid_to_shard.keys()

    def items(self):
        for key in self.uid_to_shard:
            yield key, self[key]

    def __contains__(self, key):
        return key in self.uid_to_shard


def _load_sharded_mapping(path, expected_format=None):
    obj = _torch_load_trusted(path)
    if isinstance(obj, dict) and obj.get("__format__") in {
        "sharded_gvp_v1",
        "sharded_esm_pocket_v1",
    }:
        if expected_format is not None and obj.get("__format__") != expected_format:
            raise ValueError(
                f"Expected {expected_format}, found {obj.get('__format__')} in {path}"
            )
        manifest_path = obj["manifest_path"]
        if not os.path.isabs(manifest_path):
            manifest_path = os.path.join(os.path.dirname(path), manifest_path)
        return LazyShardMapping(manifest_path)
    return obj


def load_protein_gvp_data(path):
    protein_obj = _torch_load_trusted(path)
    if isinstance(protein_obj, dict) and protein_obj.get("__format__") == "sharded_gvp_v1":
        manifest_path = protein_obj["manifest_path"]
        if not os.path.isabs(manifest_path):
            manifest_path = os.path.join(os.path.dirname(path), manifest_path)
        return LazyShardMapping(manifest_path)
    return protein_obj


def load_pocket_node_feature_data(path):
    return _load_sharded_mapping(path, expected_format="sharded_esm_pocket_v1")

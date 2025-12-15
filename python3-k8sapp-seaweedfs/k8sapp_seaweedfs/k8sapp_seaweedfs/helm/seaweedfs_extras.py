#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
from sysinv.common import exception

from k8sapp_seaweedfs.common import constants as app_constants
from k8sapp_seaweedfs.helm import storage

class SeaweedfsExtrasHelm(storage.BaseHelm):
    """Sysinv Helm plugin for the seaweedfs-extras chart."""

    CHART = app_constants.HELM_CHART_SEAWEEDFS_EXTRAS
    HELM_RELEASE = app_constants.HELM_CHART_SEAWEEDFS_EXTRAS
    SERVICE_NAME = app_constants.HELM_APP_SEAWEEDFS
    NAMESPACE = app_constants.HELM_NS_SEAWEEDFS

    def get_overrides(self, namespace=None):
        controller_replicas = self._num_replicas_for_platform_app()

        overrides = {
            self.NAMESPACE: {
                "controller": {"replicas": controller_replicas},
            }
        }

        if namespace in self.SUPPORTED_NAMESPACES:
            return overrides.get(namespace, {})
        elif namespace:
            raise exception.InvalidHelmNamespace(chart=self.CHART, namespace=namespace)
        else:
            return overrides

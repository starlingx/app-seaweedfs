#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#

from sysinv.common import exception

from k8sapp_seaweedfs.common import constants as app_constants
from k8sapp_seaweedfs.helm import storage


class SeaweedfsOperatorHelm(storage.StorageBaseHelm):
    """ Class to encapsulate helm operations for the SeaweedFS Operator chart. """

    CHART = app_constants.HELM_CHART_SEAWEEDFS_OPERATOR
    HELM_RELEASE = app_constants.FLUXCD_HELMRELEASE_SEAWEEDFS_OPERATOR
    SERVICE_NAME = app_constants.HELM_APP_SEAWEEDFS
    NAMESPACE = app_constants.HELM_NS_SEAWEEDFS

    def get_overrides(self, namespace=None):
        overrides = {
            self.NAMESPACE: {
                "webhook": {"enabled": True},
            }
        }
        if namespace in self.SUPPORTED_NAMESPACES:
            return overrides.get(namespace, {})
        elif namespace:
            raise exception.InvalidHelmNamespace(chart=self.CHART, namespace=namespace)
        else:
            return overrides

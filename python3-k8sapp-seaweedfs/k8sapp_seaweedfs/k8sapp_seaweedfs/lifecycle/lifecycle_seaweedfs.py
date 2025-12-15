#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#

from oslo_log import log as logging

from sysinv.common import constants
from sysinv.common import kubernetes
from sysinv.common import utils as cutils
from sysinv.helm import lifecycle_base
from sysinv.helm import lifecycle_utils
from sysinv.helm.lifecycle_constants import LifecycleConstants

from k8sapp_seaweedfs.common import constants as app_constants

LOG = logging.getLogger(__name__)


class SeaweedfsAppLifecycleOperator(lifecycle_base.AppLifecycleOperator):
    SEAWEED_CRGROUP = "seaweed.seaweedfs.com"
    SEAWEED_NAMESPACE = app_constants.HELM_NS_SEAWEEDFS

    def app_lifecycle_actions(self, context, conductor_obj, app_op, app, hook_info):
        """Perform lifecycle actions for an operation."""

        # FluxCD request hooks
        if hook_info.lifecycle_type == LifecycleConstants.APP_LIFECYCLE_TYPE_RBD:
            return
        # Resources
        elif hook_info.lifecycle_type == LifecycleConstants.APP_LIFECYCLE_TYPE_RESOURCE:
            if hook_info.operation == constants.APP_APPLY_OP:
                if hook_info.relative_timing == LifecycleConstants.APP_LIFECYCLE_TIMING_PRE:
                    lifecycle_utils.create_local_registry_secrets(app_op, app, hook_info)
                    return lifecycle_utils.add_pod_security_admission_controller_labels(app_op, app, hook_info)
            elif (hook_info.operation == constants.APP_REMOVE_OP and
                    hook_info.relative_timing == LifecycleConstants.APP_LIFECYCLE_TIMING_POST):
                return lifecycle_utils.delete_local_registry_secrets(app_op, app, hook_info)
            elif hook_info.operation == constants.APP_DELETE_OP:
                return self._delete_pvcs_and_pvs()

        # Keep default behavior for other hooks
        super(SeaweedfsAppLifecycleOperator, self).app_lifecycle_actions(
            context, conductor_obj, app_op, app, hook_info
        )

    def _delete_pvcs_and_pvs(self):
        """Delete PVCs in the SeaweedFS namespace and their associated PVs.

        This is called as part of the SeaweedFS application removal flow to
        ensure that leftover volumes are cleaned up.
        """

        # Delete all PVCs in the SeaweedFS namespace (best-effort).
        pvc_delete_cmd = [
            "kubectl", "--kubeconfig", kubernetes.KUBERNETES_ADMIN_CONF,
            "delete", "pvc",
            "-n", self.SEAWEED_NAMESPACE,
            "--all", "--ignore-not-found"
        ]
        stdout, stderr = cutils.trycmd(*pvc_delete_cmd)
        LOG.info("Deleting PVCs in namespace %s; stdout: %s ; stderr: %s",
                  self.SEAWEED_NAMESPACE, stdout, stderr)

        # Find PVs whose claimRef.namespace is the SeaweedFS namespace
        pv_list_cmd = [
            "kubectl", "--kubeconfig", kubernetes.KUBERNETES_ADMIN_CONF,
            "get", "pv",
            "-o=jsonpath='{.items[?(@.spec.claimRef.namespace==\"%s\")].metadata.name}'"
            % self.SEAWEED_NAMESPACE,
        ]
        stdout, stderr = cutils.trycmd(*pv_list_cmd)
        if stderr:
            LOG.error("Failed to list PVs for namespace %s: %s",
                      self.SEAWEED_NAMESPACE, stderr)
            return

        pvs = stdout.replace("'", "").strip().split(" ")
        for pv_name in pvs:
            if not pv_name:
                continue
            pv_delete_cmd = [
                "kubectl", "--kubeconfig", kubernetes.KUBERNETES_ADMIN_CONF,
                "delete", "pv", pv_name, "--ignore-not-found"
            ]
            d_out, d_err = cutils.trycmd(*pv_delete_cmd)
            LOG.info("Deleting PV %s; stdout: %s ; stderr: %s",
                      pv_name, d_out, d_err)

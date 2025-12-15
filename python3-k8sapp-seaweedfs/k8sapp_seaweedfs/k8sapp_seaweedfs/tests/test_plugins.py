#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#

from k8sapp_seaweedfs.common import constants as app_constants

from sysinv.tests.db import base as dbbase


class K8SAppSeaweedFSAppMixin(object):
    app_name = app_constants.HELM_APP_SEAWEEDFS
    path_name = app_name + '.tgz'

    def setUp(self):
        super(K8SAppSeaweedFSAppMixin, self).setUp()


class K8SAppSeaweedFSControllerTestCase(K8SAppSeaweedFSAppMixin,
                                          dbbase.BaseIPv6Mixin,
                                          dbbase.ControllerHostTestCase):
    pass


class K8SAppSeaweedFSAIOTestCase(K8SAppSeaweedFSAppMixin,
                                   dbbase.AIOSimplexHostTestCase):
    pass

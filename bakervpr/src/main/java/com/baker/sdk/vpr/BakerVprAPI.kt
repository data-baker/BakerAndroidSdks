package com.baker.sdk.vpr


/**
 * 声纹识别API
 *@author xujian
 *@date 2021/11/11
 */
class BakerVprAPI {

    companion object {
        private const val host_pro = "https://openapi.data-baker.com/"
        private const val vpr_host = host_pro

        private const val token_pro = "https://openapi.data-baker.com/"
        private const val token_host = token_pro

        /**
         * 获取token URL
         */
        internal const val BAKER_GET_TOKEN = "${token_host}oauth/2.0/token"

        /**
         * 创建声纹库，拿到registerid 的URL
         */
        internal const val BAKER_VPR_CREATE_ID = "${vpr_host}vpr/createid"

        /**
         *声纹注册
         */
        internal const val BAKER_VPR_REGISTER = "${vpr_host}vpr/register"

        /**
         * 声纹验证(1:1)
         */
        internal const val BAKER_VPR_MATCH_RATIO_1 = "${vpr_host}vpr/match"

        /**
         * 查询声纹状态码
         */
        internal const val BAKER_VPR_STATUS = "${vpr_host}vpr/status"

        /**
         * 删除声纹
         */
        internal const val BAKER_VPR_DELETE = "${vpr_host}vpr/delete"

        /**
         * 声纹对比（1:N）
         */
        internal const val BAKER_VPR_SEARCH = "${vpr_host}vpr/search"

    }

}
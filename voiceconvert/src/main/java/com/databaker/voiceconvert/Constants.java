package com.databaker.voiceconvert;

public class Constants {

    private static final String ERROR_CODE_PREFIX = "191";

    /**
     * 没有token，先进行鉴权
     */
    public static final String ERROR_NO_TOKEN = ERROR_CODE_PREFIX + "80001";


    /**
     * 网络请求出错
     */
    public static final String ERROR_WEB_SOCKET = ERROR_CODE_PREFIX + "80002";

    /**
     * 无录音权限
     */
    public static final String ERROR_NO_PERMISSION = ERROR_CODE_PREFIX + "80003";

    /**
     * 用户未同意隐私政策，禁止采集音频
     */
    public static final String ERROR_NO_PRIVACY_AGREED = ERROR_CODE_PREFIX + "80004";

    /**
     * 录音时长超过设定上限，已自动停止
     */
    public static final String ERROR_RECORD_OVERTIME = ERROR_CODE_PREFIX + "80005";

    public static final int bufferSizeForUpload = 5120;
}

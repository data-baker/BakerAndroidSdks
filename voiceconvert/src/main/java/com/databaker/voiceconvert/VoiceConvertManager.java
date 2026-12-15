package com.databaker.voiceconvert;

import android.Manifest;
import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.os.Build;
import android.text.TextUtils;

import androidx.core.app.ActivityCompat;

import com.baker.sdk.basecomponent.util.Util;
import com.baker.sdk.http.BakerTokenManager;
import com.baker.sdk.http.CallbackListener;
import com.baker.sdk.http.WebSocketClient;
import com.databaker.voiceconvert.bean.AudioReq;
import com.databaker.voiceconvert.bean.AudioResp;
import com.databaker.voiceconvert.callback.AuthCallback;
import com.databaker.voiceconvert.callback.VoiceConvertCallBack;
import com.databaker.voiceconvert.util.ArrayUtils;
import com.databaker.voiceconvert.util.Utils;
import com.google.gson.Gson;

import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.Arrays;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

import okhttp3.Response;
import okhttp3.WebSocket;
import okhttp3.WebSocketListener;
import okio.ByteString;

import static android.content.pm.PackageManager.PERMISSION_GRANTED;
import static com.databaker.voiceconvert.Constants.ERROR_NO_PERMISSION;
import static com.databaker.voiceconvert.Constants.ERROR_NO_PRIVACY_AGREED;
import static com.databaker.voiceconvert.Constants.ERROR_NO_TOKEN;
import static com.databaker.voiceconvert.Constants.ERROR_RECORD_OVERTIME;
import static com.databaker.voiceconvert.Constants.ERROR_WEB_SOCKET;

public class VoiceConvertManager {
    private Context mContext = null;
    private BakerTokenManager tokenManager;
    private String token;
    private String mVoiceName = "Vc_jiaojiao";
    private boolean enableVad = false;
    private boolean enableAlign = false;
    private VoiceConvertCallBack mCallBack;
    private WebSocketClient webSocketClient;
    private boolean needRecorder = true;
    /**
     * 单次录音时长上限，默认 60 秒，防止后台长时间采集。
     */
    private long maxRecordDuration = 60 * 1000L;
    private long recordStartTime = 0L;
    private boolean personalizedDisplayEnabled = false;

    public void init(@NotNull Context context, @NotNull String clientId, @NotNull String clientSecret, AuthCallback authCallback) {
        mContext = context;

        if (!VoiceConvertPrivacyConfig.isPrivacyPolicyAgreed()) {
            if (authCallback != null) {
                authCallback.onError(new IllegalStateException(
                        "用户尚未同意《标贝声音转换SDK隐私政策》，请先调用"
                                + "VoiceConvertPrivacyConfig.setPrivacyPolicyAgreed(true)"));
            }
            return;
        }

        if (TextUtils.isEmpty(clientId)) {
            if (authCallback != null) {
                authCallback.onError(new IllegalArgumentException("缺少ClientId"));
            }
            return;
        }
        if (TextUtils.isEmpty(clientSecret)) {
            if (authCallback != null) {
                authCallback.onError(new IllegalArgumentException("缺少Secret"));
            }
            return;
        }

        try {
            if (!Util.checkConnectNetwork(mContext)) {
                if (authCallback != null) {
                    authCallback.onError(new RuntimeException("网络连接不可用"));
                    return;
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
            if (authCallback != null) {
                authCallback.onError(e);
                return;
            }
        }

        //调用授权
        tokenManager = new BakerTokenManager();
        tokenManager.authentication(clientId, clientSecret, new CallbackListener<String>() {
            @Override
            public void onSuccess(String response) {
                token = response;
                if (authCallback != null) {
                    authCallback.onSuccess();
                    return;
                }
            }

            @Override
            public void onFailure(Exception e) {
                Utils.log("voice convert sdk init token error, " + e.getMessage());
                e.printStackTrace();
                if (authCallback != null) {
                    authCallback.onError(new RuntimeException("baker long time asr sdk init token error, " + e.getMessage()));
                    return;
                }
            }
        });
    }

    /**
     * 使用sdk内部唤起的录音，进行声音转换
     */
    public void startFromMic(VoiceConvertCallBack callBack) {
        mCallBack = callBack;
        if (!VoiceConvertPrivacyConfig.isPrivacyPolicyAgreed()) {
            onError(ERROR_NO_PRIVACY_AGREED, "用户未同意隐私政策，禁止采集音频", "");
            return;
        }
        if (Build.VERSION.SDK_INT > 23) {
            int resultCode = ActivityCompat.checkSelfPermission(mContext, Manifest.permission.RECORD_AUDIO);
            if (resultCode != PERMISSION_GRANTED) {
                onError(ERROR_NO_PERMISSION, "没有申请录音的权限，请申请 Manifest.permission.RECORD_AUDIO 权限", "");
                return;
            }
        }

        if (TextUtils.isEmpty(token)) {
            onError(ERROR_NO_TOKEN, "请先调用 init 方法初始化", "");
            return;
        }
        needRecorder = true;
        startWebSocket();
    }

    /**
     * 声音文件或者app内录音数据转换
     */
    public void startFromBytes(VoiceConvertCallBack callBack) {
        mCallBack = callBack;
        if (!VoiceConvertPrivacyConfig.isPrivacyPolicyAgreed()) {
            onError(ERROR_NO_PRIVACY_AGREED, "用户未同意隐私政策，禁止上传音频", "");
            return;
        }
        if (TextUtils.isEmpty(token)) {
            onError(ERROR_NO_TOKEN, "请先调用 init 方法初始化", "");
            return;
        }
        needRecorder = false;
        startWebSocket();
    }

    public void sendAudio(byte[] byteArray, boolean isLast) {
        if (!VoiceConvertPrivacyConfig.isPrivacyPolicyAgreed()) {
            onError(ERROR_NO_PRIVACY_AGREED, "用户未同意隐私政策，禁止上传音频", "");
            return;
        }
        if (TextUtils.isEmpty(token)) {
            onError(ERROR_NO_TOKEN, "请先调用 init 方法初始化", "");
            return;
        }
        if (webSocketClient == null || webSocketClient.getWebSocket() == null) {
            onError(ERROR_WEB_SOCKET, "webSocket is null,请先调用 startFromBytes 方法建立连接", "");
            return;
        }
        packageAudioSend(byteArray, isLast);
    }

    private void startWebSocket() {
        if (webSocketClient == null) {
            webSocketClient = new WebSocketClient("wss://openapi.data-baker.com/ws/voice_conversion");
        }
        webSocketClient.start(webSocketListener);
    }

    private final WebSocketListener webSocketListener = new WebSocketListener() {
        @Override
        public void onOpen(@NotNull WebSocket webSocket, @NotNull Response response) {
            super.onOpen(webSocket, response);
            if (mCallBack != null) {
                mCallBack.onReady();
            }
            if (needRecorder) {
                startRecord();
            }
        }

        @Override
        public void onMessage(@NotNull WebSocket webSocket, @NotNull ByteString bytes) {
            try {
                byte[] resultByteArray = bytes.toByteArray();
                byte[] prefixArray = Arrays.copyOfRange(resultByteArray, 0, 4);
                int length = (prefixArray[0] << 24) + (prefixArray[1] << 16) + (prefixArray[2] << 8) + prefixArray[3];
                if (length > 0) {
                    byte[] jsonArray = Arrays.copyOfRange(resultByteArray, 4, 4 + length);
                    byte[] audioArray = Arrays.copyOfRange(resultByteArray, 4 + length, resultByteArray.length);
                    String jsonStr = new String(jsonArray);
                    AudioResp audioResp = new Gson().fromJson(jsonStr, AudioResp.class);
                    if (audioResp.getErrcode() == 0 && mCallBack != null) {
                        if (audioResp.isLastpkg()) {
                            mCallBack.onAudioOutput(audioArray, true, audioResp.getTraceid());
                            stopConvert();
                        } else {
                            mCallBack.onAudioOutput(audioArray, false, audioResp.getTraceid());
                        }
                    } else {
                        onError(audioResp.getErrcode() + "", audioResp.getErrmsg(), audioResp.getTraceid());
                        stopConvert();
                    }
                } else {
                    onError(ERROR_WEB_SOCKET, "解析JSON长度出错", "");
                    stopConvert();
                }
            } catch (Exception e) {
                e.printStackTrace();
                onError(ERROR_WEB_SOCKET, "非法异常" + e.getMessage(), "");
                stopConvert();
            }
        }

        @Override
        public void onFailure(@NotNull WebSocket webSocket, @NotNull Throwable t, @Nullable Response response) {
            if (webSocketClient != null && webSocketClient.getCancelSocket() != null
                    && !webSocket.equals(webSocketClient.getCancelSocket())) {
                onError(ERROR_WEB_SOCKET, t.getMessage(), "");
            }
        }
    };

    private void packageAudioSend(byte[] audioArray, boolean isLast) {
        AudioReq req = new AudioReq(token, mVoiceName, enableVad, enableAlign, isLast);
        String json = new Gson().toJson(req);
        byte[] jsonArray = ArrayUtils.toByteArray(json);
        byte[] arrayPrefix = new byte[4];
        arrayPrefix[0] = (byte) (jsonArray.length >> 24 & 0xFF);
        arrayPrefix[1] = (byte) (jsonArray.length >> 16 & 0xFF);
        arrayPrefix[2] = (byte) (jsonArray.length >> 8 & 0xFF);
        arrayPrefix[3] = (byte) (jsonArray.length & 0xFF);
        byte[] resultBA = ArrayUtils.plus(ArrayUtils.plus(arrayPrefix, jsonArray), audioArray);
        if (webSocketClient != null) {
            if (webSocketClient.getWebSocket() != null) {
                webSocketClient.getWebSocket().send(new ByteString(resultBA));
            }
        }
    }

    public void setVoiceName(String voiceName) {
        mVoiceName = voiceName;
    }

    public void setVadEnable(boolean bool) {
        enableVad = bool;
    }

    public void setAudioAlign(boolean bool) {
        enableAlign = bool;
    }

    /**
     * 设置是否允许个性化内容展示。
     *
     * <p>本 SDK <b>不含</b>定向推送、个性化推荐与广告投放能力。该接口为合规声明接口：
     * 无论传入 true 或 false，SDK 均不会进行任何个性化推荐或信息推送，
     * 也不会基于用户信息构建画像。</p>
     *
     * @param enabled 接入方业务侧的个性化展示开关，SDK 侧不产生实际推送行为
     */
    public void setPersonalizedDisplayEnabled(boolean enabled) {
        this.personalizedDisplayEnabled = enabled;
        Utils.log("personalizedDisplayEnabled = " + enabled + "（SDK 不具备推送能力）");
    }

    /**
     * 查询个性化展示开关状态。
     */
    public boolean isPersonalizedDisplayEnabled() {
        return personalizedDisplayEnabled;
    }

    /**
     * 设置单次录音时长上限，防止长时间采集。
     *
     * @param durationMs 上限毫秒数，小于等于 0 表示不限制；默认 60000（60 秒）
     */
    public void setMaxRecordDuration(long durationMs) {
        this.maxRecordDuration = durationMs;
    }

    public void stopConvert() {
        if (webSocketClient != null) {
            if (webSocketClient.getWebSocket() != null) {
                webSocketClient.getWebSocket().close(1001, null);
            }
        }
    }

    private final Runnable runnable = new Runnable() {
        @Override
        public void run() {
            int readsize = 0;
            // new一个byte数组用来存一些字节数据，大小为缓冲区大小
            byte[] audiodata;
            while (status == Status.STATUS_START) {
                //可能已被 stopAndReleaseRecord() 释放，避免空指针
                final AudioRecord record = audioRecord;
                if (record == null) {
                    Utils.log("audioRecord released, stop reading");
                    break;
                }
                //超过单次录音时长上限，自动停止采集，避免长时间后台录音
                if (maxRecordDuration > 0
                        && System.currentTimeMillis() - recordStartTime > maxRecordDuration) {
                    Utils.log("record duration limit reached, auto stop");
                    stopRecord();
                    packageAudioSend(new byte[]{}, true);
                    if (mCallBack != null) {
                        mCallBack.onError(ERROR_RECORD_OVERTIME,
                                "录音时长已超过设定上限，已自动停止", "");
                    }
                    break;
                }
                audiodata = new byte[Constants.bufferSizeForUpload];
                readsize = record.read(audiodata, 0, Constants.bufferSizeForUpload);
                if (readsize == Constants.bufferSizeForUpload) {
                    Utils.log("readsize = " + readsize);
                    packageAudioSend(audiodata, false);
                    calculateVolume(audiodata);
                } else {
                    Utils.log("readsize < 0, " + readsize);
                    status = Status.STATUS_STOP;
                    if (readsize > 0) {
                        packageAudioSend(audiodata, true);
                        calculateVolume(audiodata);
                    } else {
                        packageAudioSend(new byte[]{}, true);
                    }
                }
            }
        }
    };

    /**
     * 开始录音
     */
    public void startRecord() {
        if (!VoiceConvertPrivacyConfig.isPrivacyPolicyAgreed()) {
            onError(ERROR_NO_PRIVACY_AGREED, "用户未同意隐私政策，禁止采集音频", "");
            return;
        }
        if (mCallBack != null) {
            //采集前知情提示，接入方应在此向用户明示正在录音
            mCallBack.onRecordWillStart();
        }
        if (audioRecord == null) {
            // 获得缓冲区字节大小
            bufferSizeInBytes = AudioRecord.getMinBufferSize(AUDIO_SAMPLE_RATE,
                    AUDIO_CHANNEL, AUDIO_ENCODING);
            audioRecord = new AudioRecord(AUDIO_INPUT, AUDIO_SAMPLE_RATE, AUDIO_CHANNEL, AUDIO_ENCODING, bufferSizeInBytes);
        }
        if (audioRecord.getRecordingState() == AudioRecord.RECORDSTATE_RECORDING
                || status == Status.STATUS_START) {
            audioRecord.stop();
            //将录音状态设置成正在录音状态
            status = Status.STATUS_STOP;
        }
        audioRecord.startRecording();
        recordStartTime = System.currentTimeMillis();
        if (mCallBack != null) {
            mCallBack.canSpeech();
        }
        //将录音状态设置成正在录音状态
        status = Status.STATUS_START;
        mSingleExecutorServiceForOrderRequest.submit(runnable);
    }

    public void stopRecord() {
        if (audioRecord != null) {
            audioRecord.stop();
        }
        //将录音状态设置成正在录音状态
        status = Status.STATUS_STOP;
        recordStartTime = 0L;
    }

    private long time;

    private void calculateVolume(byte[] audioData) {
        long currentTime = System.currentTimeMillis();
        if (currentTime - time > 100) {
            short[] shorts = toShorts(audioData);
            int nMaxAmp = 0;
            int arrLen = shorts.length;
            int peakIndex;
            for (peakIndex = 0; peakIndex < arrLen; peakIndex++) {
                if (shorts[peakIndex] >= nMaxAmp) {
                    nMaxAmp = shorts[peakIndex];
                }
            }
//            int volume = (int) (20 * Math.log10(nMaxAmp / 0.6));
            int volume = (int) (20 * Math.log10(nMaxAmp));

            if (mCallBack != null) {
                mCallBack.onOriginData(audioData, volume);
            }
            time = currentTime;
        }
    }

    private short[] toShorts(byte[] audioData) {
        short[] shorts = new short[audioData.length / 2];
        ByteBuffer.wrap(audioData).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer().get(shorts);
        return shorts;
    }

    private void onError(String errorCode, String errorMsg, String traceId) {
        if (mCallBack != null) {
            mCallBack.onError(errorCode, errorMsg, traceId);
        }
    }

    //************************************************ 以下是mic配置相关信息 *************************************
    private static final LinkedBlockingQueue<Runnable> AudioRecordQueue = new LinkedBlockingQueue<>(10);
    private static final ExecutorService mSingleExecutorServiceForOrderRequest =
            new ThreadPoolExecutor(1, 1, 10, TimeUnit.SECONDS, AudioRecordQueue);
    //音频输入-麦克风
    private final static int AUDIO_INPUT = MediaRecorder.AudioSource.MIC;
    //采用频率
    //44100是目前的标准，但是某些设备仍然支持22050，16000，11025
    //采样频率一般共分为22.05KHz、44.1KHz、48KHz三个等级
    private static final int AUDIO_SAMPLE_RATE = 16000;
    //声道 单声道
    private final static int AUDIO_CHANNEL = AudioFormat.CHANNEL_IN_MONO;
    //编码
    private final static int AUDIO_ENCODING = AudioFormat.ENCODING_PCM_16BIT;
    // 缓冲区字节大小
    private int bufferSizeInBytes = 0;

    //录音对象
    private AudioRecord audioRecord;

    //录音状态
    private Status status = Status.STATUS_NO_READY;

    /**
     * 录音对象的状态
     */
    public enum Status {
        //未开始
        STATUS_NO_READY,
        //预备
        STATUS_READY,
        //录音
        STATUS_START,
        //停止
        STATUS_STOP
    }
    //************************************************ mic配置相关信息 END *************************************

    public void release() {
        stopConvert();

        if (audioRecord != null) {
            audioRecord.release();
            audioRecord = null;
        }

        if (mCallBack != null) {
            mCallBack = null;
        }
    }

    /**
     * 立即停止采集并释放麦克风资源。
     *
     * <p>建议在承载转换功能的页面或 Fragment 的 {@code onDestroy} 中调用，
     * 确保页面销毁后不再占用麦克风、不再上传音频。</p>
     */
    public void stopAndReleaseRecord() {
        stopRecord();
        if (audioRecord != null) {
            try {
                audioRecord.release();
            } catch (Exception e) {
                Utils.log("release audioRecord error: " + e.getMessage());
            }
            audioRecord = null;
        }
        status = Status.STATUS_NO_READY;
    }
}

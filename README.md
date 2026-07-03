# Agnes AI 全能整合插件
适配 TongFlow 平台标准插件规范，一站式接入 Agnes 全部能力：
文本对话、AI文生图、图片生成视频

## 一、插件信息
- 插件ID：tongflow-api-agnes-all
- 支持插槽：gen-text / image-gen / gen-video
- 接口地址：https://apihub.agnes-ai.com
- 免费额度：无限期免费

## 二、前置准备
1. 注册 Agnes 开发者平台  
   https://platform.agnes-ai.com/
2. 进入 API Keys 创建密钥，复制 sk- 开头密钥

## 三、环境变量配置
### Windows
```cmd
set AGNES_API_KEY=你的sk密钥
set AGNES_TEXT_MODEL=agnes-2.0-flash
set AGNES_IMAGE_MODEL=agnes-image-2.1-flash
set AGNES_VIDEO_MODEL=agnes-video-v2.0

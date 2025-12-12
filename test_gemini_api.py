"""
测试 Gemini API 接口
依次测试不同的 API 端点，找出可用的
"""
import requests
import json
from config import QWEN_API_KEY, QWEN_MODEL

# 禁用SSL警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 要测试的接口（确认正确的端点）
test_url = "https://api.nuwaapi.com/v1/chat/completions"

# 测试不同的模型名称格式
test_models = [
    "gemini-3-pro",
    "gemini-3-pro-preview",
    "gemini-3-pro-preview-thinking",
    "google/gemini-3-pro",
    "models/gemini-3-pro",
]

# 测试用的简单请求
def create_payload(model_name):
    return {
        "model": model_name,
        "messages": [
            {
                "role": "user",
                "content": "Hello, say 'test successful' if you can hear me."
            }
        ],
        "temperature": 0.7,
        "max_tokens": 50
    }

headers = {
    "Authorization": f"Bearer {QWEN_API_KEY}",
    "Content-Type": "application/json"
}

print("="*80)
print("🧪 测试 Gemini API 模型名称")
print("="*80)
print(f"🔗 API 端点: {test_url}")
print(f"🔑 API Key: {QWEN_API_KEY[:20]}...{QWEN_API_KEY[-10:]}")
print("="*80)
print()

for i, model_name in enumerate(test_models, 1):
    print(f"\n【测试 {i}/{len(test_models)}】模型名称: {model_name}")
    print("-" * 80)
    
    test_payload = create_payload(model_name)
    
    try:
        # 尝试发送请求
        response = requests.post(
            test_url,
            headers=headers,
            json=test_payload,
            timeout=30,
            verify=False
        )
        
        print(f"✅ HTTP 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print(f"📄 响应内容类型: {response.headers.get('Content-Type', 'unknown')}")
            print(f"📄 响应文本前200字符: {response.text[:200]}")
            
            try:
                result = response.json()
                if response.status_code == 200:
                    print(f"✅ 请求成功！")
                    print(f"📝 响应内容: {result.get('choices', [{}])[0].get('message', {}).get('content', 'N/A')[:100]}")
                    print(f"\n🎉 找到可用模型名称: {model_name}")
                    print(f"💡 请在 config.py 中使用: QWEN_MODEL = \"{model_name}\"")
                    break
                else:
                    error_info = result.get('error', {})
                    error_msg = error_info.get('message', '未知错误')
                    print(f"❌ 错误: {error_msg}")
            except json.JSONDecodeError:
                print(f"⚠️ 响应不是 JSON 格式")
                print(f"📄 完整响应: {response.text[:500]}")
        else:
            print(f"❌ 请求失败")
            try:
                error_json = response.json()
                print(f"📄 错误信息: {json.dumps(error_json, indent=2, ensure_ascii=False)}")
            except:
                print(f"📄 响应文本: {response.text[:200]}")
                
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求异常: {str(e)}")
    except Exception as e:
        print(f"❌ 未知错误: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print()

print("\n" + "="*80)
print("测试完成")
print("="*80)


"""
检查API额度的工具脚本
"""
import requests
from config import QWEN_API_KEY, QWEN_API_URL, QWEN_MODEL

def check_api_quota():
    """检查API额度和连接"""
    print("="*80)
    print("🔍 API额度检查工具")
    print("="*80)
    
    print(f"\n📋 API配置信息:")
    print(f"  API URL: {QWEN_API_URL}")
    print(f"  Model: {QWEN_MODEL}")
    print(f"  API Key: {QWEN_API_KEY[:20]}...{QWEN_API_KEY[-10:] if len(QWEN_API_KEY) > 30 else QWEN_API_KEY}")
    
    print(f"\n🧪 测试API连接...")
    
    # 尝试发送一个简单的测试请求
    headers = {
        "Authorization": f"Bearer {QWEN_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": QWEN_MODEL,
        "messages": [
            {"role": "user", "content": "Hello"}
        ],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(
            QWEN_API_URL,
            headers=headers,
            json=payload,
            timeout=30,
            verify=False
        )
        
        print(f"  状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("  ✅ API连接正常")
            result = response.json()
            if "usage" in result:
                print(f"  📊 Token使用: {result['usage']}")
        elif response.status_code == 403:
            print("  ❌ API额度不足或权限问题")
            try:
                error_json = response.json()
                if "error" in error_json:
                    error_detail = error_json["error"]
                    print(f"  📝 错误信息: {error_detail.get('message', '未知错误')}")
                    print(f"  🔑 错误代码: {error_detail.get('code', '未知')}")
            except:
                print(f"  📝 响应内容: {response.text[:200]}")
        else:
            print(f"  ⚠️  API返回异常状态码: {response.status_code}")
            print(f"  📝 响应内容: {response.text[:200]}")
            
    except Exception as e:
        print(f"  ❌ 连接失败: {e}")
    
    print("\n" + "="*80)
    print("💡 关于额度问题的说明:")
    print("="*80)
    print("""
1. API计费可能有延迟
   - 实际消耗的额度可能还没有更新到账户余额
   - 建议等待几分钟后重试

2. 剩余额度显示为负数
   - 说明已经透支了额度
   - 需要充值或等待结算周期

3. 检查步骤：
   a) 登录API服务商控制台查看实际余额
   b) 检查账单和消费记录
   c) 确认使用的是正确的API密钥
   d) 如果余额充足，联系API服务商技术支持

4. 如果余额充足但仍报错：
   - 可能是API服务商的计费系统问题
   - 建议联系API服务商技术支持
   - 或者等待一段时间后重试
    """)

if __name__ == "__main__":
    check_api_quota()




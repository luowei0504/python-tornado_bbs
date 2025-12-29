import asyncio
import aiohttp
import time
import random
from typing import Dict, List
from datetime import datetime

# 配置信息
BASE_URL = "http://localhost:8888"
CONCURRENT_USERS = 100  # 并发用户数
TEST_DURATION = 20  # 测试持续时间（秒）
RESPONSE_TIME_THRESHOLD = 0.5  # 响应时间阈值（秒）

# 初始化用户信息
USER_PREFIX = "user"
USER_PASSWORD = "123456"

# 需要测试的接口列表
TEST_ENDPOINTS = [
    ("GET", "/", "首页"),
    ("GET", "/ranking", "排行榜"),
    ("GET", "/user", "个人页面"),
]

# 测试结果统计
class TestStats:
    def __init__(self):
        self.total_requests = 0
        self.success_requests = 0
        self.failed_requests = 0
        self.total_response_time = 0.0
        self.response_times: List[float] = []
        self.fast_requests = 0  # 响应时间<500ms的请求数
        self.slow_requests = 0  # 响应时间>=500ms的请求数
        self.response_time_threshold = RESPONSE_TIME_THRESHOLD
        self.errors: List[str] = []
        self.preparation_start_time = datetime.now()
        self.test_start_time = None
        self.test_end_time = None
    
    # 开始测试计时
    def start_test(self):
        self.test_start_time = datetime.now()
    
    # 结束测试计时
    def end_test(self):
        self.test_end_time = datetime.now()
    
    # 添加成功请求
    def add_success(self, response_time: float):
        self.total_requests += 1
        self.success_requests += 1
        self.total_response_time += response_time
        self.response_times.append(response_time)
        
        # 统计响应时间分布
        if response_time < self.response_time_threshold:
            self.fast_requests += 1
        else:
            self.slow_requests += 1
    
    # 添加失败请求
    def add_failure(self, error: str):
        self.total_requests += 1
        self.failed_requests += 1
        self.errors.append(error)
    
    # 获取测试统计信息
    def get_stats(self) -> Dict:
        avg_response_time = self.total_response_time / self.success_requests if self.success_requests > 0 else 0
        min_response_time = min(self.response_times) if self.response_times else 0
        max_response_time = max(self.response_times) if self.response_times else 0
        success_rate = (self.success_requests / self.total_requests) * 100 if self.total_requests > 0 else 0
        
        # 计算响应时间分布
        fast_rate = (self.fast_requests / self.success_requests) * 100 if self.success_requests > 0 else 0
        slow_rate = (self.slow_requests / self.success_requests) * 100 if self.success_requests > 0 else 0
        
        # 计算各个阶段的时间
        preparation_time = (self.test_start_time - self.preparation_start_time).total_seconds() if self.test_start_time else 0
        test_duration = (self.test_end_time - self.test_start_time).total_seconds() if self.test_start_time and self.test_end_time else 0
        cleanup_time = (self.cleanup_end_time - self.test_end_time).total_seconds() if self.test_end_time and hasattr(self, 'cleanup_end_time') else 0
        total_duration = preparation_time + test_duration + cleanup_time
        
        return {
            "total_requests": self.total_requests,
            "success_requests": self.success_requests,
            "failed_requests": self.failed_requests,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "fast_requests": self.fast_requests,
            "slow_requests": self.slow_requests,
            "fast_rate": fast_rate,
            "slow_rate": slow_rate,
            "response_time_threshold": self.response_time_threshold,
            "preparation_time": preparation_time,
            "test_duration": test_duration,
            "cleanup_time": cleanup_time,
            "total_duration": total_duration
        }

# 单个用户的测试任务
class UserTestTask:
    def __init__(self, user_id: int, session: aiohttp.ClientSession, stats: TestStats):
        self.user_id = user_id
        self.username = f"{USER_PREFIX}{user_id:02d}"
        self.password = USER_PASSWORD
        self.session = session
        self.stats = stats
        self.logged_in = False
    # 用户登录
    async def login(self) -> bool:
        try:
            login_data = {
                "username": self.username,
                "password": self.password
            }
            
            async with self.session.post(f"{BASE_URL}/login", data=login_data, allow_redirects=False) as response:
                if response.status in [302, 200]:
                    self.logged_in = True
                    return True
                return False
        except Exception as e:
            self.stats.add_failure(f"用户{self.username}登录失败: {str(e)}")
            return False
    # 发送请求
    async def make_request(self, method: str, url: str, description: str) -> bool:
        try:
            start_time = time.time()
            
            if method == "GET":
                async with self.session.get(f"{BASE_URL}{url}") as response:
                    response_time = time.time() - start_time
                    if response.status == 200:
                        self.stats.add_success(response_time)
                        return True
                    else:
                        self.stats.add_failure(f"{description}请求失败: {response.status}")
                        return False
            elif method == "POST":
                # 这里可以扩展POST请求的处理
                pass
                
        except Exception as e:
            self.stats.add_failure(f"{description}请求异常: {str(e)}")
            return False
    
    # 访问同一篇帖子（使用帖子ID 1）
    async def visit_same_post(self) -> bool:
        post_id = 1
        return await self.make_request("GET", f"/post/{post_id}", f"访问帖子 {post_id}")
    
    # 访问不同的帖子（随机选择帖子ID 1-10）
    async def visit_different_posts(self) -> bool:
        post_id = random.randint(1, 10)
        return await self.make_request("GET", f"/post/{post_id}", f"访问帖子 {post_id}")
    # 运行用户测试任务
    async def run(self, stop_event: asyncio.Event):
        # 先登录
        if not await self.login():
            print(f"❌ 用户 {self.username} 登录失败")
            return
        
        print(f"✅ 用户 {self.username} 登录成功")
        
        # 等待测试开始信号
        while not stop_event.is_set() and self.stats.test_start_time is None:
            await asyncio.sleep(0.1)
        
        # 持续发送请求直到停止
        while not stop_event.is_set():
            # 随机选择一个测试操作：接口请求或帖子访问
            test_operation = random.choice([
                "endpoint",
                "same_post",
                "different_post"
            ])
            
            if test_operation == "endpoint":
                # 随机选择一个接口
                method, url, description = random.choice(TEST_ENDPOINTS)
                await self.make_request(method, url, description)
            elif test_operation == "same_post":
                # 访问同一篇帖子
                await self.visit_same_post()
            elif test_operation == "different_post":
                # 访问不同的帖子
                await self.visit_different_posts()
            
            # 随机等待一段时间
            await asyncio.sleep(random.uniform(0.5, 2.0))

# 并发测试主函数
async def run_concurrent_test():
    stats = TestStats()
    stop_event = asyncio.Event()
    
    print(f"🚀 开始并发测试: {CONCURRENT_USERS}个用户，持续{TEST_DURATION}秒")
    print(f"📍 测试地址: {BASE_URL}")
    print(f"📋 测试接口: {[desc for _, _, desc in TEST_ENDPOINTS]}")
    print("=" * 60)
    
    # 创建客户端会话
    connector = aiohttp.TCPConnector(limit=CONCURRENT_USERS)
    async with aiohttp.ClientSession(connector=connector) as session:
        # 创建所有用户任务
        tasks = []
        for user_id in range(1, CONCURRENT_USERS + 1):
            user_task = UserTestTask(user_id, session, stats)
            tasks.append(asyncio.create_task(user_task.run(stop_event)))
        
        # 等待所有用户登录完成
        await asyncio.sleep(1)  # 给用户一些时间登录
        
        # 开始正式测试计时
        stats.start_test()
        print(f"⏱️  正式测试开始，将持续{TEST_DURATION}秒")
        
        # 等待测试持续时间
        await asyncio.sleep(TEST_DURATION)
        
        # 结束测试计时
        stats.end_test()
        print(f"⏹️  测试时间结束，正在停止所有任务...")
        
        # 停止所有任务
        stop_event.set()
        await asyncio.gather(*tasks, return_exceptions=True)
    
    # 输出测试结果
    result_str = []
    result_str.append("=" * 60)
    result_str.append("📊 并发测试结果")
    result_str.append("=" * 60)
    
    test_stats = stats.get_stats()
    
    result_str.append(f"总请求数: {test_stats['total_requests']}")
    result_str.append(f"成功请求数: {test_stats['success_requests']}")
    result_str.append(f"失败请求数: {test_stats['failed_requests']}")
    result_str.append(f"成功率: {test_stats['success_rate']:.2f}%")
    result_str.append(f"平均响应时间: {test_stats['avg_response_time']:.3f}秒")
    result_str.append(f"最小响应时间: {test_stats['min_response_time']:.3f}秒")
    result_str.append(f"最大响应时间: {test_stats['max_response_time']:.3f}秒")
    result_str.append("")
    result_str.append(f"🚦 响应时间分布 (阈值: {test_stats['response_time_threshold']}秒):")
    result_str.append(f"快速请求 (<{test_stats['response_time_threshold']}秒): {test_stats['fast_requests']} 个 ({test_stats['fast_rate']:.2f}%)")
    result_str.append(f"慢速请求 (≥{test_stats['response_time_threshold']}秒): {test_stats['slow_requests']} 个 ({test_stats['slow_rate']:.2f}%)")
    result_str.append("")
    result_str.append("⏱️  时间统计:")
    result_str.append(f"准备时间: {test_stats['preparation_time']:.3f}秒")
    result_str.append(f"测试时间: {test_stats['test_duration']:.3f}秒")
    result_str.append(f"总时间: {test_stats['total_duration']:.3f}秒")
    
    if stats.errors:
        result_str.append("\n❌ 部分错误信息:")
        for error in stats.errors[:10]:  # 只显示前10个错误
            result_str.append(f"  - {error}")
        if len(stats.errors) > 10:
            result_str.append(f"  - ... 还有 {len(stats.errors) - 10} 个错误")
    
    # 打印到控制台
    for line in result_str:
        print(line)
    
    # 输出到文件
    with open("test_result.txt", "w", encoding="utf-8") as f:
        for line in result_str:
            f.write(line + "\n")
    
    print(f"\n📄 测试结果已保存到 test_result.txt 文件")

if __name__ == "__main__":
    print(f"🎯 Tornado BBS 并发测试 {CONCURRENT_USERS}个用户，持续{TEST_DURATION}秒")
    print("=" * 60)

    try:
        import aiohttp
    except ImportError:
        print("❌ 请先安装aiohttp库: pip install aiohttp")
        exit(1)
    
    # 运行测试
    try:
        asyncio.run(run_concurrent_test())
    except KeyboardInterrupt:
        print("\n⚠️  测试被中断")
    except Exception as e:
        print(f"\n❌ 测试出错: {str(e)}")
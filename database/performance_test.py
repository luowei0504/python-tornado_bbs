import asyncio
import time
import logging
import json
from typing import Dict, List, Any
import psutil
import os

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 导入数据库和缓存模块
from database import db, init_database, close_database
from database.queries import UserQuery, PostQuery, CommentQuery
from database.cache import cache_manager

class PerformanceTest:
    def __init__(self):
        self.user_query = None
        self.post_query = None
        self.comment_query = None
        self.results = {
            "tests": {},
            "system": {}
        }

    async def setup(self):
        """设置测试环境"""
        await init_database()
        self.user_query = UserQuery(db)
        self.post_query = PostQuery(db)
        self.comment_query = CommentQuery(db)
        logger.info("✅ 测试环境设置完成")

    async def teardown(self):
        """清理测试环境"""
        await close_database()
        logger.info("✅ 测试环境清理完成")

    def get_system_metrics(self) -> Dict[str, Any]:
        """获取系统性能指标"""
        process = psutil.Process(os.getpid())
        mem_info = process.memory_info()
        cpu_percent = psutil.cpu_percent(interval=0.1)
        return {
            "cpu_percent": cpu_percent,
            "memory_used_mb": round(mem_info.rss / (1024 * 1024), 2),
            "database_connections": getattr(db.pool, '_size', 0) if hasattr(db, 'pool') else 0
        }

    async def measure_query_time(self, test_name: str, func, *args, **kwargs) -> float:
        """测量单个查询的执行时间"""
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        execution_time = (end_time - start_time) * 1000  # 转换为毫秒
        logger.info(f"📊 {test_name} 执行时间: {execution_time:.2f} ms")
        return execution_time

    async def measure_concurrent_queries(self, test_name: str, func, *args, concurrency: int = 10, iterations: int = 100, **kwargs) -> Dict[str, Any]:
        """测量并发查询的性能"""
        async def execute_query():
            start = time.time()
            await func(*args, **kwargs)
            return time.time() - start

        # 执行并发查询
        start_time = time.time()
        tasks = []
        for _ in range(iterations):
            if concurrency > 1:
                batch_tasks = [execute_query() for _ in range(concurrency)]
                await asyncio.gather(*batch_tasks)
            else:
                await execute_query()
        total_time = time.time() - start_time

        total_queries = iterations * concurrency
        throughput = total_queries / total_time
        avg_time_per_query = (total_time / total_queries) * 1000  # 毫秒

        logger.info(f"📊 {test_name} 并发测试:")
        logger.info(f"   并发数: {concurrency}")
        logger.info(f"   总查询数: {total_queries}")
        logger.info(f"   总时间: {total_time:.2f} 秒")
        logger.info(f"   吞吐量: {throughput:.2f} 查询/秒")
        logger.info(f"   平均查询时间: {avg_time_per_query:.2f} ms")

        return {
            "total_time": total_time,
            "total_queries": total_queries,
            "throughput": throughput,
            "avg_time_per_query": avg_time_per_query,
            "concurrency": concurrency
        }

    async def run_user_queries_test(self):
        """测试用户查询性能"""
        logger.info("\n🚀 开始用户查询性能测试...")
        user_id = 1  # 假设存在ID为1的用户
        username = "testuser"  # 假设存在用户名为testuser的用户

        # 测试单个查询
        tests = [
            ("get_user_by_id", self.user_query.get_user_by_id, user_id),
            ("get_user_by_username", self.user_query.get_user_by_username, username)
        ]

        for test_name, func, arg in tests:
            times = []
            for _ in range(10):  # 重复10次取平均值
                time_taken = await self.measure_query_time(f"{test_name}", func, arg)
                times.append(time_taken)
            avg_time = sum(times) / len(times)
            self.results["tests"][test_name] = {
                "avg_time_ms": round(avg_time, 2),
                "all_times": times
            }

        # 测试并发查询
        concurrent_results = await self.measure_concurrent_queries(
            "get_user_by_id_concurrent",
            self.user_query.get_user_by_id,
            user_id,
            concurrency=20,
            iterations=50
        )
        self.results["tests"]["get_user_by_id_concurrent"] = concurrent_results

    async def run_post_queries_test(self):
        """测试帖子查询性能"""
        logger.info("\n🚀 开始帖子查询性能测试...")
        post_id = 1  # 假设存在ID为1的帖子

        # 测试单个查询
        times = []
        for _ in range(10):
            time_taken = await self.measure_query_time("get_post_by_id", self.post_query.get_post_by_id, post_id)
            times.append(time_taken)
        avg_time = sum(times) / len(times)
        self.results["tests"]["get_post_by_id"] = {
            "avg_time_ms": round(avg_time, 2),
            "all_times": times
        }

        # 测试并发查询
        concurrent_results = await self.measure_concurrent_queries(
            "get_post_by_id_concurrent",
            self.post_query.get_post_by_id,
            post_id,
            concurrency=20,
            iterations=50
        )
        self.results["tests"]["get_post_by_id_concurrent"] = concurrent_results

    async def run_comment_queries_test(self):
        """测试评论查询性能"""
        logger.info("\n🚀 开始评论查询性能测试...")
        post_id = 1  # 假设存在ID为1的帖子

        # 测试单个查询
        times = []
        for _ in range(10):
            time_taken = await self.measure_query_time("get_comments_by_post", self.comment_query.get_comments_by_post, post_id)
            times.append(time_taken)
        avg_time = sum(times) / len(times)
        self.results["tests"]["get_comments_by_post"] = {
            "avg_time_ms": round(avg_time, 2),
            "all_times": times
        }

        # 测试并发查询
        concurrent_results = await self.measure_concurrent_queries(
            "get_comments_by_post_concurrent",
            self.comment_query.get_comments_by_post,
            post_id,
            concurrency=20,
            iterations=50
        )
        self.results["tests"]["get_comments_by_post_concurrent"] = concurrent_results

    async def run_cache_effectiveness_test(self):
        """测试缓存有效性"""
        logger.info("\n🚀 开始缓存有效性测试...")
        user_id = 1

        # 清除缓存
        await cache_manager.delete(f"user:{user_id}")
        await cache_manager.delete(f"user:username:testuser")

        # 第一次查询（不命中缓存）
        cache_miss_time = await self.measure_query_time("get_user_by_id_cache_miss", self.user_query.get_user_by_id, user_id)

        # 第二次查询（命中缓存）
        cache_hit_time = await self.measure_query_time("get_user_by_id_cache_hit", self.user_query.get_user_by_id, user_id)

        self.results["tests"]["cache_effectiveness"] = {
            "cache_miss_time_ms": round(cache_miss_time, 2),
            "cache_hit_time_ms": round(cache_hit_time, 2),
            "improvement_ratio": round(cache_miss_time / cache_hit_time, 2) if cache_hit_time > 0 else 0
        }
        logger.info(f"📈 缓存提升倍数: {self.results['tests']['cache_effectiveness']['improvement_ratio']}x")

    async def run_all_tests(self):
        """运行所有性能测试"""
        logger.info("🎉 开始性能测试套件")

        # 记录系统初始状态
        self.results["system"]["initial"] = self.get_system_metrics()

        # 运行各项测试
        await self.run_user_queries_test()
        await self.run_post_queries_test()
        await self.run_comment_queries_test()
        await self.run_cache_effectiveness_test()

        # 记录系统最终状态
        self.results["system"]["final"] = self.get_system_metrics()

        # 保存测试结果
        with open("performance_test_results.json", "w", encoding="utf-8") as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)

        logger.info("\n📊 性能测试结果汇总:")
        logger.info(json.dumps(self.results, ensure_ascii=False, indent=2))
        logger.info("\n✅ 所有性能测试完成!")

        return self.results


async def main():
    """主函数"""
    tester = PerformanceTest()
    try:
        await tester.setup()
        await tester.run_all_tests()
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}", exc_info=True)
    finally:
        await tester.teardown()


if __name__ == "__main__":
    asyncio.run(main())
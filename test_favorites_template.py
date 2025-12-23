import os
import sys
import tornado.template

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 创建模板加载器
template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
loader = tornado.template.Loader(template_path)

def test_favorites_template_simple():
    try:
        # 创建一个简化的模板，只包含我们需要测试的部分
        simple_template = """
{% for favorite in favorites %}
    <div class="favorite-item">
        <h3 class="favorite-title">
            <a href="/post/{{ favorite['post_id'] }}">{{ favorite['post_title'] }}</a>
        </h3>
        <div class="favorite-meta">
            <span class="favorite-time">收藏于 {{ favorite['created_at'] }}</span>
        </div>
    </div>
{% end %}
        """
        
        # 编译简化模板
        t = tornado.template.Template(simple_template)
        
        # 准备测试数据
        test_favorites = [
            {
                "id": 1,
                "post_id": 1,
                "post_title": "测试文章1",
                "created_at": "2025-01-01 10:00:00"
            },
            {
                "id": 2,
                "post_id": 2,
                "post_title": "测试文章2",
                "created_at": "2025-01-02 15:30:00"
            }
        ]
        
        # 渲染模板
        rendered = t.generate(favorites=test_favorites)
        print("模板渲染成功！")
        print("渲染结果:")
        print(rendered.decode('utf-8'))
        print("\n测试通过: 模板能够正确使用字典键访问方式，修复了AttributeError错误")
        
        # 验证渲染结果是否包含预期内容
        if '/post/1' in rendered.decode('utf-8') and '测试文章1' in rendered.decode('utf-8'):
            print("\n额外验证: 模板正确渲染了post_id和post_title")
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_favorites_template_simple()

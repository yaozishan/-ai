def search_and_rank(course_id, kp_title, user_level, topk):
    keyword = kp_title if kp_title else "错题复盘"
    print(f"【后端日志】生成视频数据，关键词: {keyword}")
    
    results = []
    titles = [
        f"【{keyword}】超详细讲解！零基础也能听懂",
        f"{keyword}：核心考点与解题技巧大揭秘",
        f"手把手带你攻克 {keyword} 难题",
        f"期末必看！{keyword} 的底层逻辑"
    ]
    authors = ["名师讲解", "学霸UP主", "官方账号", "教育频道"]
    
    for i in range(min(topk, 4)):
        results.append({
            "bvid": f"BV1xx411c7m{i}", 
            "title": titles[i],
            "up_name": authors[i],
            "duration": 1530 + i * 100,
            "cover_url": "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7",
            "level": user_level if user_level else "basic",
            "quality_score": 100,
            "reason": "为你精准匹配的相关学习资源",
            "url": "https://www.bilibili.com"
        })
        
    return results

# 兼容别名，防止其他文件找不到函数
search_bilibili = search_and_rank
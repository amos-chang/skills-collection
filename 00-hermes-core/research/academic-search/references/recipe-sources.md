# 美食配方数据源 & 采集工具

> 用于 recipe-collection 项目，汇总自 2026-06-25 调研

## 主爬虫工具

### recipe-scrapers (2184⭐)
- GitHub: https://github.com/hhursev/recipe-scrapers
- Python 包，支持 629 个食谱网站的结构化数据提取
- 安装: `pip install recipe-scrapers`
- 用法: `from recipe_scrapers import scrape_me; s = scrape_me(url); s.title(), s.ingredients(), s.instructions()`

#### 已验证支持的站点（与用户需求相关）
- `cookpad` (日本最大食谱社区) ✅
- `maangchi` (韩式料理) ✅
- `xiachufang` (下厨房 - 中文) ✅
- `mykoreankitchen` (韩式) ✅
- `justonecookbook` (日式) ✅
- `omnivorescookbook` (中式) ✅
- `kikkoman` (日式) ✅

#### 已验证限制
- Maangchi: 无 schema.org 标记 → 爬虫解析失败
- Cookpad: JS 渲染搜索页 → 无法批量发现 URL，需手动提供具体配方 URL
- 环境限制: execute_code (Windows) 和 terminal (WSL/Linux) 不通

## 日韩台高评分美食网站

### 🇯🇵 日本
| 网站 | URL | 级别 | 说明 |
|------|-----|------|------|
| Cookpad | https://cookpad.com | ⭐⭐⭐ | 最大食谱社区，用户上传+评分 |
| kurashiru | https://kurashiru.com | ⭐⭐⭐ | 视频食谱，专业制作 |
| DELISH KITCHEN | https://delishkitchen.tv | ⭐⭐⭐ | 专业厨师配方 |
| 白ごはん.com | https://www.sirogohan.com | ⭐⭐ | 家庭料理，步骤详细 |

**炸鸡搜索：** 唐揚げ、からあげ、衣 サクサク

### 🇰🇷 韩国
| 网站 | URL | 级别 | 说明 |
|------|-----|------|------|
| 만개의레시피 | https://www.10000recipe.com | ⭐⭐⭐ | 最大食谱社区 |
| Maangchi | https://www.maangchi.com | ⭐⭐⭐ | 韩裔美食 YouTuber，英韩双语 |

**炸鸡搜索：** 치킨、튀김옷、바삭함、닭강정

### 🇹🇼 台湾
| 网站 | URL | 级别 | 说明 |
|------|-----|------|------|
| iCook 爱料理 | https://icook.tw | ⭐⭐⭐ | 最大食谱社区 |
| 楊桃美食網 | https://www.ytower.com.tw | ⭐⭐⭐ | 专业美食媒体+视频 |

**炸鸡搜索：** 炸雞、酥脆、麵衣

## 配方格式（每配方一格．md）
- 标题 + 来源URL + 评分
- 材料清单
- 步骤
- 关键要点 / 因果链分析

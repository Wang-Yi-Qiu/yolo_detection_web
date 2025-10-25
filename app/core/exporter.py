"""
检测结果导出模块
"""
import pandas as pd
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from io import BytesIO
import base64

class DetectionExporter:
    """检测结果导出器"""
    
    def __init__(self):
        self.export_dir = Path("exports")
        self.export_dir.mkdir(exist_ok=True)
    
    def export_to_excel(self, data: Dict[str, Any]) -> BytesIO:
        """导出为Excel格式"""
        # 创建DataFrame
        results = data.get('results', [])
        if not results:
            # 创建空的DataFrame
            df = pd.DataFrame(columns=['序号', '对象类别', '置信度', 'X坐标', 'Y坐标', '宽度', '高度'])
        else:
            # 转换检测结果为表格数据
            rows = []
            for i, result in enumerate(results, 1):
                box = result.get('box', [0, 0, 0, 0])
                rows.append({
                    '序号': i,
                    '对象类别': result.get('class', '未知'),
                    '置信度': f"{result.get('confidence', 0) * 100:.1f}%",
                    'X坐标': box[0] if len(box) > 0 else 0,
                    'Y坐标': box[1] if len(box) > 1 else 0,
                    '宽度': box[2] if len(box) > 2 else 0,
                    '高度': box[3] if len(box) > 3 else 0
                })
            df = pd.DataFrame(rows)
        
        # 创建Excel文件
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # 写入检测结果
            df.to_excel(writer, sheet_name='检测结果', index=False)
            
            # 写入元数据
            meta_data = {
                '文件名': data.get('filename', '未知'),
                '检测时间': data.get('timestamp', datetime.now().isoformat()),
                '检测对象数': len(results),
                '检测模型': 'YOLOv11n',
                '系统版本': '1.0.0'
            }
            meta_df = pd.DataFrame(list(meta_data.items()), columns=['属性', '值'])
            meta_df.to_excel(writer, sheet_name='元数据', index=False)
            
            # 如果有检测结果，创建统计表
            if results:
                # 按类别统计
                class_counts = {}
                confidence_sum = {}
                for result in results:
                    class_name = result.get('class', '未知')
                    confidence = result.get('confidence', 0)
                    
                    if class_name in class_counts:
                        class_counts[class_name] += 1
                        confidence_sum[class_name] += confidence
                    else:
                        class_counts[class_name] = 1
                        confidence_sum[class_name] = confidence
                
                stats_rows = []
                for class_name, count in class_counts.items():
                    avg_confidence = confidence_sum[class_name] / count
                    stats_rows.append({
                        '对象类别': class_name,
                        '检测数量': count,
                        '平均置信度': f"{avg_confidence * 100:.1f}%",
                        '占比': f"{count / len(results) * 100:.1f}%"
                    })
                
                stats_df = pd.DataFrame(stats_rows)
                stats_df.to_excel(writer, sheet_name='统计分析', index=False)
        
        buffer.seek(0)
        return buffer
    
    def export_to_html(self, data: Dict[str, Any]) -> str:
        """导出为HTML格式"""
        results = data.get('results', [])
        filename = data.get('filename', '未知文件')
        timestamp = data.get('timestamp', datetime.now().isoformat())
        
        # 生成HTML内容
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>目标检测结果 - {filename}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .meta-info {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 30px;
            border-left: 5px solid #667eea;
        }}
        
        .meta-info h3 {{
            margin-top: 0;
            color: #667eea;
        }}
        
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }}
        
        .meta-item {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        }}
        
        .meta-label {{
            font-weight: bold;
            color: #666;
        }}
        
        .meta-value {{
            color: #333;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        th, td {{
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        
        th {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            font-weight: bold;
        }}
        
        tr:hover {{
            background: #f8f9fa;
        }}
        
        .confidence {{
            color: #28a745;
            font-weight: bold;
        }}
        
        .class-name {{
            color: #667eea;
            font-weight: bold;
        }}
        
        .stats-section {{
            margin-top: 40px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 10px;
        }}
        
        .stat-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        
        .no-results {{
            text-align: center;
            padding: 50px;
            color: #666;
            font-style: italic;
        }}
        
        @media print {{
            body {{
                background: white;
            }}
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 目标检测结果报告</h1>
            <p>基于 YOLOv11 的智能图像识别</p>
        </div>
        
        <div class="content">
            <div class="meta-info">
                <h3>📋 检测信息</h3>
                <div class="meta-grid">
                    <div class="meta-item">
                        <span class="meta-label">文件名:</span>
                        <span class="meta-value">{filename}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">检测时间:</span>
                        <span class="meta-value">{datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M:%S')}</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">检测模型:</span>
                        <span class="meta-value">YOLOv11n</span>
                    </div>
                    <div class="meta-item">
                        <span class="meta-label">检测对象数:</span>
                        <span class="meta-value">{len(results)}</span>
                    </div>
                </div>
            </div>
"""
        
        if results:
            # 统计信息
            class_counts = {}
            total_confidence = 0
            for result in results:
                class_name = result.get('class', '未知')
                confidence = result.get('confidence', 0)
                total_confidence += confidence
                
                if class_name in class_counts:
                    class_counts[class_name] += 1
                else:
                    class_counts[class_name] = 1
            
            avg_confidence = total_confidence / len(results) if results else 0
            unique_classes = len(class_counts)
            
            html_content += f"""
            <div class="stats-section">
                <h3>📊 统计概览</h3>
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number">{len(results)}</div>
                        <div class="stat-label">检测对象总数</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{unique_classes}</div>
                        <div class="stat-label">对象类别数</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{avg_confidence * 100:.1f}%</div>
                        <div class="stat-label">平均置信度</div>
                    </div>
                </div>
            </div>
            
            <h3>🔍 详细检测结果</h3>
            <table>
                <thead>
                    <tr>
                        <th>序号</th>
                        <th>对象类别</th>
                        <th>置信度</th>
                        <th>位置坐标 (X, Y)</th>
                        <th>尺寸 (宽, 高)</th>
                    </tr>
                </thead>
                <tbody>
"""
            
            for i, result in enumerate(results, 1):
                class_name = result.get('class', '未知')
                confidence = result.get('confidence', 0) * 100
                box = result.get('box', [0, 0, 0, 0])
                
                html_content += f"""
                    <tr>
                        <td>{i}</td>
                        <td class="class-name">{class_name}</td>
                        <td class="confidence">{confidence:.1f}%</td>
                        <td>({box[0]}, {box[1]})</td>
                        <td>{box[2]} × {box[3]}</td>
                    </tr>
"""
            
            html_content += """
                </tbody>
            </table>
            
            <h3>📈 类别分布</h3>
            <table>
                <thead>
                    <tr>
                        <th>对象类别</th>
                        <th>检测数量</th>
                        <th>占比</th>
                    </tr>
                </thead>
                <tbody>
"""
            
            for class_name, count in class_counts.items():
                percentage = count / len(results) * 100
                html_content += f"""
                    <tr>
                        <td class="class-name">{class_name}</td>
                        <td>{count}</td>
                        <td>{percentage:.1f}%</td>
                    </tr>
"""
            
            html_content += """
                </tbody>
            </table>
"""
        else:
            html_content += """
            <div class="no-results">
                <h3>未检测到任何对象</h3>
                <p>图像中没有发现可识别的对象</p>
            </div>
"""
        
        html_content += f"""
        </div>
    </div>
    
    <script>
        // 添加打印功能
        window.onload = function() {{
            console.log('检测结果报告已加载');
        }};
    </script>
</body>
</html>
"""
        
        return html_content
    
    def generate_detailed_report(self, data: Dict[str, Any]) -> str:
        """生成详细报告（用于在线查看）"""
        return self.export_to_html(data) 
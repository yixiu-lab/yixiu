"""Data-aware tool planner; optional model proposes only allowlisted tool calls.

Numerical arguments are always frozen by the user-approved task. A model cannot
skip QC, invoke code, alter evidence or make the internal review decision.
"""
import json
import os
from services.pv_remote import TOOLS

def tool_schemas():
    return [dict(type='function',function=dict(name=t['id'],description=t['description'],parameters=dict(type='object',properties={},additionalProperties=False))) for t in TOOLS]

def plan(catalog,parameters,goal):
    required={'blue','green','red','nir','swir16','scl'}
    if len(catalog.get('scenes',[]))!=2:raise ValueError('变化分析需要两期影像')
    for scene in catalog['scenes']:
        if not required.issubset(scene['assets']):raise ValueError('波段不足，不能规划水体变化工具')
        if any(not x.get('boa_offset_already_applied') and x.get('declared_offset')!=x.get('offset') for x in scene['calibration'].values()):raise ValueError('辐射校准依据不完整')
    ids=[t['id'] for t in TOOLS]
    observations=[f'发现两期 Sentinel-2 L2A，日期为 '+ ' / '.join(s['datetime'][:10] for s in catalog['scenes']),f'具备绿光、短波红外、红光、近红外及 SCL，选择 MNDWI + NDVI + 云影门控',f'共同目标网格为 {catalog["pixel_size_m"]}m；源数据已落盘，工具不再联网取图', '缺少法定界线与现场样本，处置结论必须保留补正或现场核验入口']
    engine='data-driven-local';model_note='模型未参与；按数据能力规划并由本地注册工具计算'
    # Opt-in when the user supplies the API later. Invalid model plans are
    # explicitly rejected and use the validated local scientific workflow.
    if os.getenv('PV_AGENT_USE_MODEL')=='1':
        try:
            from services.ai_gateway import ai_agent
            if ai_agent.settings.configured:
                text=ai_agent.chat(messages=[{'role':'system','content':'你是遥感工具规划器。只输出JSON对象，格式{"tool_calls":[{"name":"quality","arguments":{}},...] }。必须按quality,reflectance,indices,change,report顺序调用全部工具。禁止计算数字、跳过质检、修改参数或批准复核。工具:'+json.dumps(tool_schemas(),ensure_ascii=False)},{'role':'user','content':json.dumps(dict(goal=goal,observations=observations,approved_parameters=parameters),ensure_ascii=False)}],temperature=0,max_tokens=800)
                proposed=json.loads(text.strip().removeprefix('```json').removesuffix('```').strip())
                calls=proposed['tool_calls']
                if [c['name'] for c in calls]!=ids or any(c.get('arguments',{}) for c in calls):raise ValueError('模型计划超出允许范围')
                engine='configured-model';model_note='模型规划已通过工具白名单与前置顺序校验，数值由本地工具计算'
            else:model_note='已启用模型规划但未发现API配置，使用本地数据规划'
        except Exception as exc:
            model_note='模型计划未通过或连接未完成，已采用本地科学流程；'+type(exc).__name__
    return dict(engine=engine,goal=goal,observations=observations,tool_calls=[dict(name=t['id'],arguments={},expected_output=t['description']) for t in TOOLS],frozen_parameters=parameters,model_note=model_note,policy='工具只能读本地白名单数据和写当前任务目录；复核结论由人登记')

<template>
  <article class="panel spatial-decision">
    <div class="panel-heading">
      <Icon name="shield" />
      <h2>方案研判与下一步</h2>
      <span class="chip">依据当前批次</span>
    </div>
    <div class="decision-grid">
      <div>
        <h3>
          {{
            run.metrics.compliant_area_m2 > 0
              ? "已形成可继续校核的避让方案"
              : "当前条件下没有有效保留用地"
          }}
        </h3>
        <p>
          原红线直接压占
          {{ ha(run.metrics.overlap_area_m2) }} ha；完成缓冲与碎片清理后保留
          {{ ha(run.metrics.compliant_area_m2) }} ha。{{
            run.geometry_metrics?.parcel_count || 0
          }}
          个地块需结合阵列及目标容量判断使用价值。
        </p>
        <p v-if="project?.target_mw">
          目标 {{ project.target_mw }} MWp。{{
            run.design
              ? run.design.capacity_mwp >= project.target_mw
                ? "当前二维排布达到目标容量。"
                : "当前二维排布尚未达到目标，需要重新选择或调整范围。"
              : "尚未完成阵列几何排布，不能据面积直接确认目标可实现。"
          }}
        </p>
        <div class="button-row">
          <button
            class="primary"
            :disabled="!run.metrics.compliant_area_m2"
            @click="$emit('revise')"
          >
            用保留地块建立修订红线<Icon name="arrow" :size="15" /></button
          ><button @click="$emit('review')">登记理由并内部复核</button>
        </div>
        <small
          >建立修订红线会创建新输入，保留父方案依据，重新质检后才能生成新版本。</small
        >
      </div>
      <ol class="decision-checks">
        <li>
          <Icon name="check" />
          <div>
            <b>空间证据</b
            ><span>{{
              run.area_budget
                ? "面积收支已校核，分项与总压占去重"
                : "历史方案需重新分析补齐收支证据"
            }}</span>
          </div>
        </li>
        <li>
          <Icon :name="run.design ? 'check' : 'clock'" />
          <div>
            <b>可布置性</b
            ><span>{{
              run.design
                ? run.design.table_count +
                  "桌 / " +
                  run.design.capacity_mwp +
                  " MWp，二维几何结果"
                : "待计算阵列；面积经验容量仅作参考"
            }}</span>
          </div>
        </li>
        <li>
          <Icon name="info" />
          <div>
            <b>资料与适用范围</b
            ><span>当前为演示约束；实际项目需权威底图、地形及并网核查</span>
          </div>
        </li>
        <li>
          <Icon name="file" />
          <div>
            <b>内部处置</b
            ><span
              >提交时记录选址依据、未解决事项与下一步要求，不能只写“通过”</span
            >
          </div>
        </li>
      </ol>
    </div>
  </article>
</template>
<script setup>
import Icon from "./PvIcon.vue";
defineProps({ run: Object, project: Object });
defineEmits(["revise", "review"]);
const ha = (v) =>
  (Number(v || 0) / 10000).toLocaleString("zh-CN", {
    maximumFractionDigits: 2,
  });
</script>

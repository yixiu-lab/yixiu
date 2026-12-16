/**
 * 轻量 Markdown 渲染（零依赖）
 *
 * 只支持 AI 回复里实际会出现的语法：标题、加粗/斜体、行内代码、代码块、
 * 有序/无序列表、引用、表格、分隔线、链接。
 *
 * 安全：先整体转义 HTML，再做语法替换，因此不会执行注入的标签或脚本；
 * 链接只允许 http/https，其余一律降级为纯文本。
 */

const ESCAPE_MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }

const escapeHtml = (text) => String(text).replace(/[&<>"']/g, (ch) => ESCAPE_MAP[ch])

const inline = (text) => {
  let out = escapeHtml(text)
  // 行内代码优先，避免里面的符号被后续规则处理
  const codes = []
  out = out.replace(/`([^`]+)`/g, (_, code) => {
    codes.push(code)
    return `\u0000CODE${codes.length - 1}\u0000`
  })
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  out = out.replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
  out = out.replace(/~~([^~]+)~~/g, '<del>$1</del>')
  out = out.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
  out = out.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => `<code>${codes[Number(i)]}</code>`)
  return out
}

const isTableRow = (line) => /^\s*\|.*\|\s*$/.test(line)
const isTableSep = (line) => /^\s*\|[\s:|-]+\|\s*$/.test(line) && line.includes('-')

const splitRow = (line) =>
  line.trim().replace(/^\||\|$/g, '').split('|').map((cell) => cell.trim())

export function renderMarkdown(source) {
  const text = String(source ?? '').replace(/\r\n?/g, '\n')
  if (!text.trim()) return ''

  const lines = text.split('\n')
  const html = []
  let i = 0

  while (i < lines.length) {
    const line = lines[i]

    // 代码块
    if (/^\s*```/.test(line)) {
      const lang = line.replace(/^\s*```/, '').trim()
      const buf = []
      i += 1
      while (i < lines.length && !/^\s*```/.test(lines[i])) {
        buf.push(lines[i]); i += 1
      }
      i += 1
      html.push(`<pre class="md-pre"${lang ? ` data-lang="${escapeHtml(lang)}"` : ''}><code>${escapeHtml(buf.join('\n'))}</code></pre>`)
      continue
    }

    // 表格
    if (isTableRow(line) && i + 1 < lines.length && isTableSep(lines[i + 1])) {
      const head = splitRow(line)
      i += 2
      const rows = []
      while (i < lines.length && isTableRow(lines[i])) {
        rows.push(splitRow(lines[i])); i += 1
      }
      const thead = head.map((c) => `<th>${inline(c)}</th>`).join('')
      const tbody = rows
        .map((r) => `<tr>${r.map((c) => `<td>${inline(c)}</td>`).join('')}</tr>`)
        .join('')
      html.push(`<div class="md-table-wrap"><table class="md-table"><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table></div>`)
      continue
    }

    // 标题
    const heading = line.match(/^\s*(#{1,6})\s+(.*)$/)
    if (heading) {
      const level = Math.min(heading[1].length + 2, 6)
      html.push(`<h${level} class="md-h">${inline(heading[2])}</h${level}>`)
      i += 1
      continue
    }

    // 分隔线
    if (/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(line)) {
      html.push('<hr class="md-hr" />')
      i += 1
      continue
    }

    // 引用
    if (/^\s*>\s?/.test(line)) {
      const buf = []
      while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
        buf.push(lines[i].replace(/^\s*>\s?/, '')); i += 1
      }
      html.push(`<blockquote class="md-quote">${buf.map((b) => inline(b)).join('<br />')}</blockquote>`)
      continue
    }

    // 无序列表
    if (/^\s*[-*+]\s+/.test(line)) {
      const items = []
      while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*[-*+]\s+/, '')); i += 1
      }
      html.push(`<ul class="md-ul">${items.map((t) => `<li>${inline(t)}</li>`).join('')}</ul>`)
      continue
    }

    // 有序列表
    if (/^\s*\d+[.)]\s+/.test(line)) {
      const items = []
      while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+[.)]\s+/, '')); i += 1
      }
      html.push(`<ol class="md-ol">${items.map((t) => `<li>${inline(t)}</li>`).join('')}</ol>`)
      continue
    }

    // 空行
    if (!line.trim()) { i += 1; continue }

    // 段落（合并连续行）
    const para = []
    while (
      i < lines.length && lines[i].trim() &&
      !/^\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s|>\s?|```)/.test(lines[i]) &&
      !isTableRow(lines[i]) &&
      !/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(lines[i])
    ) {
      para.push(lines[i]); i += 1
    }
    html.push(`<p class="md-p">${para.map((t) => inline(t)).join('<br />')}</p>`)
  }

  return html.join('')
}

export default renderMarkdown

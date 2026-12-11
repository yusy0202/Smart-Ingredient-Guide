/**
 * 大模型返回的营养解读是 Markdown 文本，页面用 pre-wrap 纯文本渲染，
 * 直接展示会把 ** 、## 等标记原样显示出来。这里做轻量降级：
 * 去掉标题/加粗标记，列表符号换成 · ，保留换行。
 */
export function toPlainText(text: string): string {
  if (!text) return '';
  return text
    .replace(/^#{1,6}\s*/gm, '')
    .replace(/\*\*/g, '')
    .replace(/^\s*[-*]\s+/gm, '· ')
    .trim();
}

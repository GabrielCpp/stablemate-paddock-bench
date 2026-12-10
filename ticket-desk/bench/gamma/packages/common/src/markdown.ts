function escape(text: string): string {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function inline(text: string): string {
  return escape(text)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*]+)\*/g, "<em>$1</em>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" rel="noopener noreferrer">$1</a>');
}

export function renderMarkdown(source: string): string {
  const html: string[] = [];
  let list: "ul" | "ol" | undefined;
  let paragraph: string[] = [];
  let fence: string[] | undefined;

  const closeParagraph = () => {
    if (paragraph.length > 0) {
      html.push(`<p>${inline(paragraph.join(" "))}</p>`);
      paragraph = [];
    }
  };
  const closeList = () => {
    if (list) {
      html.push(`</${list}>`);
      list = undefined;
    }
  };
  const openList = (kind: "ul" | "ol") => {
    closeParagraph();
    if (list !== kind) {
      closeList();
      html.push(`<${kind}>`);
      list = kind;
    }
  };

  for (const line of source.replace(/\r\n/g, "\n").split("\n")) {
    if (line.startsWith("```")) {
      if (fence) {
        html.push(`<pre><code>${escape(fence.join("\n"))}</code></pre>`);
        fence = undefined;
      } else {
        closeParagraph();
        closeList();
        fence = [];
      }
      continue;
    }
    if (fence) {
      fence.push(line);
      continue;
    }
    const heading = /^(#{1,6})\s+(.*)$/.exec(line);
    const bullet = /^\s*[-*]\s+(.*)$/.exec(line);
    const numbered = /^\s*\d+\.\s+(.*)$/.exec(line);
    if (heading?.[1] !== undefined) {
      closeParagraph();
      closeList();
      html.push(`<h${heading[1].length}>${inline(heading[2] ?? "")}</h${heading[1].length}>`);
    } else if (bullet?.[1] !== undefined) {
      openList("ul");
      html.push(`<li>${inline(bullet[1])}</li>`);
    } else if (numbered?.[1] !== undefined) {
      openList("ol");
      html.push(`<li>${inline(numbered[1])}</li>`);
    } else if (line.trim() === "") {
      closeParagraph();
      closeList();
    } else {
      closeList();
      paragraph.push(line.trim());
    }
  }
  if (fence) {
    html.push(`<pre><code>${escape(fence.join("\n"))}</code></pre>`);
  }
  closeParagraph();
  closeList();
  return html.join("\n");
}

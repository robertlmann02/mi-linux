for (const button of document.querySelectorAll('.cmd button')) {
  button.hidden = false;
  const command = button.previousElementSibling;
  button.setAttribute('aria-label', `Copy ${command.textContent}`);
  button.setAttribute('aria-live', 'polite');
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(command.textContent);
      button.textContent = 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(command);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      button.textContent = 'Copy selection manually';
    }
  };
}

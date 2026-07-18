document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('shortenerForm');
  const urlInput = document.getElementById('urlInput');
  const submitButton = document.getElementById('submitButton');
  const message = document.getElementById('message');
  const resultBox = document.getElementById('resultBox');
  const shortUrlInput = document.getElementById('shortUrl');
  const copyButton = document.getElementById('copyButton');
  const recentLinksList = document.getElementById('recentLinksList');

  const showMessage = (text, type = 'success') => {
    message.hidden = false;
    message.textContent = text;
    message.className = `message ${type}`;
  };

  const resetMessage = () => {
    message.hidden = true;
    message.textContent = '';
    message.className = 'message';
  };

  const loadRecentLinks = async () => {
    try {
      const response = await fetch('/urls');
      const data = await response.json();

      if (!Array.isArray(data)) {
        return;
      }

      recentLinksList.innerHTML = '';
      if (data.length === 0) {
        recentLinksList.innerHTML = '<li>No links created yet.</li>';
        return;
      }

      data.slice(0, 6).forEach((item) => {
        const li = document.createElement('li');
        const original = item.original_url.length > 50 ? `${item.original_url.slice(0, 47)}...` : item.original_url;
        li.innerHTML = `<strong>${original}</strong><br><a href="${item.short_code ? `/${item.short_code}` : '#'}" target="_blank" rel="noopener noreferrer">/${item.short_code}</a>`;
        recentLinksList.appendChild(li);
      });
    } catch (error) {
      recentLinksList.innerHTML = '<li>Unable to load recent links.</li>';
    }
  };

  if (copyButton && shortUrlInput) {
    copyButton.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(shortUrlInput.value);
        copyButton.textContent = 'Copied!';
        setTimeout(() => {
          copyButton.textContent = 'Copy';
        }, 1500);
      } catch (error) {
        copyButton.textContent = 'Copy failed';
      }
    });
  }

  if (form) {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const url = urlInput.value.trim();

      if (!url) {
        showMessage('Please enter a URL.', 'error');
        return;
      }

      submitButton.disabled = true;
      submitButton.textContent = 'Shortening...';
      resetMessage();

      try {
        const response = await fetch('/shorten', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ url }),
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || 'Unable to shorten URL.');
        }

        shortUrlInput.value = data.short_url;
        resultBox.hidden = false;
        showMessage('Shortened successfully!', 'success');
        await loadRecentLinks();
      } catch (error) {
        resultBox.hidden = true;
        showMessage(error.message, 'error');
      } finally {
        submitButton.disabled = false;
        submitButton.textContent = 'Shorten URL';
      }
    });
  }

  loadRecentLinks();
});

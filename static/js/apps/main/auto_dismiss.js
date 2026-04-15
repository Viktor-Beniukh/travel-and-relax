document.addEventListener('DOMContentLoaded', function() {
  const messages = document.querySelectorAll('[id^="message-"]');
  messages.forEach(function(message) {
    setTimeout(function() {
      message.remove();
    }, 4000);
  });
});

function dismissMessages() {
  let alerts = document.querySelectorAll('#message-container > div');
  alerts.forEach((alert) => {
    setTimeout(() => {
      alert.classList.add('fade');
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 500);
      }, 3000);
  });
}

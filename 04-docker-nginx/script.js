const button = document.getElementById('status-button');
const status = document.getElementById('status');

button.addEventListener('click', () => {
    status.textContent = 'Static assets are loaded from the nginx container.';
});

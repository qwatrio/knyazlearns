console.log('modal.js loaded');
document.addEventListener('DOMContentLoaded', () => {
    function updateHeaderUser() {
    const btn = document.getElementById('openModalBtn');
    if (!btn) return;

    try {
        const raw = localStorage.getItem('knyaz_user');
        if (!raw) return;

        const user = JSON.parse(raw);
        if (user && user.username) {
            btn.textContent = user.username;
            btn.classList.remove('btn-login');
            btn.classList.add('user-name');
            btn.href = '#';
            btn.title = 'Вы вошли как ' + user.username;
        }
    } catch {
        // ignore
    }
}
    const modal = document.getElementById('anketaModal');
    const btnOpen1 = document.getElementById('openModalBtn');
    const btnOpen2 = document.getElementById('openModalLink');
    const btnClose = document.getElementById('closeModalBtn');
    const form = document.getElementById('anketaForm');
    updateHeaderUser();
    // защита от null — если что-то не найдено, не падаем
    if (!modal || !btnOpen1 || !btnOpen2 || !btnClose) {
        console.warn('modal.js: не найдены элементы модального окна');
        return;
    }

    const openModal = (e) => {
        if (e) e.preventDefault();
        modal.classList.add('active');
    };

    const closeModal = () => {
        modal.classList.remove('active');
    };

    btnOpen1.addEventListener('click', openModal);
    btnOpen2.addEventListener('click', openModal);
    btnClose.addEventListener('click', closeModal);

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            closeModal();
        }
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal.classList.contains('active')) {
            closeModal();
        }
    });

    // ---- Обработка отправки анкеты ----
    if (form) {
    form.addEventListener('submit', (e) => {
        e.preventDefault();

        const data = {
            username: form.username.value.trim(),
            age: Number(form.age.value),
            grade: form.grade.value,
            login: form.login.value.trim(),
            password: form.password.value,
        };

        localStorage.setItem('knyaz_user', JSON.stringify({
            username: data.username,
            age: data.age,
            grade: data.grade,
            login: data.login,
        }));

        const gradeToMap = {
            "8": "frontend/map.html",
            "1course": "frontend/map.html",
            "9": "frontend/map2.html",
            "2course": "frontend/map2.html",
            "10": "frontend/map3.html",
            "3course": "frontend/map3.html",
            "11": "frontend/map4.html",
            "4course": "frontend/map4.html",
        };

        const target = gradeToMap[data.grade] || "frontend/map.html";

        closeModal();
        window.location.href = target;
    });
}
});

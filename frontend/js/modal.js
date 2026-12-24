console.log('modal.js loaded');
document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('anketaModal');
    const btnOpen1 = document.getElementById('openModalBtn');
    const btnOpen2 = document.getElementById('openModalLink');
    const btnClose = document.getElementById('closeModalBtn');
    const form = document.getElementById('anketaForm');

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
            console.log('submit intercepted');
            e.preventDefault();

            const data = {
                username: form.username.value.trim(),
                age: Number(form.age.value),
                grade: form.grade.value,
                login: form.login.value.trim(),
                password: form.password.value,
            };

            // Пока просто сохраняем в localStorage (позже заменим на fetch к API)
            localStorage.setItem('knyaz_user', JSON.stringify({
                username: data.username,
                age: data.age,
                grade: data.grade,
                login: data.login,
            }));

            closeModal();

            // Переход на карту
            // Пока для 8 класса / 1 курса — map.html
            window.location.href = 'frontend/map.html';
        });
    }
});

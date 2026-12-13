document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('anketaModal');
    const btnOpen1 = document.getElementById('openModalBtn'); 
    const btnOpen2 = document.getElementById('openModalLink'); 
    const btnClose = document.getElementById('closeModalBtn');

    const openModal = (e) => {
        e.preventDefault(); 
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
});
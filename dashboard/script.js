// Navigation handling
document.addEventListener('DOMContentLoaded', function() {
    // Initialize navigation
    const navLinks = document.querySelectorAll('.navbar a');
    const sections = document.querySelectorAll('.section');

    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();

            // Remove active class from all links and sections
            navLinks.forEach(l => l.classList.remove('active'));
            sections.forEach(s => s.classList.remove('active'));

            // Add active class to clicked link
            this.classList.add('active');

            // Show corresponding section
            const targetId = this.getAttribute('href').substring(1);
            const targetSection = document.getElementById(targetId);
            if (targetSection) {
                targetSection.classList.add('active');
            }
        });
    });

    // Initialize stats
    initializeStats();

    // Load boards
    loadBoards();

    // Load version info
    loadVersionInfo();

    // Initialize board search
    initializeBoardSearch();
});

// Initialize statistics
function initializeStats() {
    // Module count
    const moduleCount = 6; // Number of main module categories
    animateCounter('module-count', 0, moduleCount, 1000);

    // Board count
    const boardCount = 41; // From our analysis
    animateCounter('board-count', 0, boardCount, 1000);

    // Driver count
    const driverCount = 25; // Approximate count
    animateCounter('driver-count', 0, driverCount, 1000);
}

// Animate counter
function animateCounter(elementId, start, end, duration) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const range = end - start;
    const increment = range / (duration / 16); // 60fps
    let current = start;

    const timer = setInterval(() => {
        current += increment;
        if (current >= end) {
            element.textContent = end;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 16);
}

// Load version information
function loadVersionInfo() {
    const versionElement = document.getElementById('version-info');
    if (versionElement) {
        versionElement.textContent = 'AUTOSAR 3.1 based (Arctic Core fork)';
    }
}

// Board data
const boards = [
    { name: 'tc399_trb', desc: 'Infineon AURIX TC399 TriBoard' },
    { name: 'jacinto6', desc: 'TI Jacinto 6 Platform' },
    { name: 'traveo_s6j328c', desc: 'Cypress Traveo S6J328C' },
    { name: 'jacinto6_vayu_evm', desc: 'TI Jacinto 6 Vayu EVM' },
    { name: 's32k144evb_0100', desc: 'NXP S32K144 Evaluation Board' },
    { name: 'no_os', desc: 'No Operating System Target' },
    { name: 'mpc5643l_spc56l', desc: 'NXP MPC5643L / STM SPC56L' },
    { name: 'mpc5744p_mmb', desc: 'NXP MPC5744P Mini Module Board' },
    { name: 'stm32f3_discovery', desc: 'ST STM32F3 Discovery Board' },
    { name: 'mpc5604b_xpc560b', desc: 'NXP MPC5604B XPC560B' },
    { name: 'mpc5644a_xpc564a', desc: 'NXP MPC5644A XPC564A' },
    { name: 'tc264_trb', desc: 'Infineon AURIX TC264 TriBoard' },
    { name: 'spc56el70_spc56l', desc: 'STM SPC56EL70 SPC56L' },
    { name: 'mpc5746c_mpc574xg_mb', desc: 'NXP MPC5746C MPC574xG MB' },
    { name: 'spc560b54_spc56xxmb', desc: 'STM SPC560B54 SPC56xxMB' },
    { name: 'stm32_stm3210c', desc: 'ST STM32 STM3210C' },
    { name: 'mpc5777c_mpc57xx_mb', desc: 'NXP MPC5777C MPC57xx MB' },
    { name: 'zynq_zc702', desc: 'Xilinx Zynq ZC702' },
    { name: 'mpc5668_gkit', desc: 'NXP MPC5668 GKIT' },
    { name: 'tmdx570ls12hdk', desc: 'TI Hercules TMS570LS12 HDK' },
    { name: 'mpc5516_it', desc: 'NXP MPC5516 IT' },
    { name: 'stm32_mcbstm32c', desc: 'ST STM32 MCBSTM32C' },
    { name: 'ti_tms570ls', desc: 'TI TMS570LS Platform' },
    { name: 'rh850f1l', desc: 'Renesas RH850/F1L' },
    { name: 'mpc5606s_xpc560s', desc: 'NXP MPC5606S XPC560S' },
    { name: 'mpc5645s_demo_v2', desc: 'NXP MPC5645S Demo V2' },
    { name: 'mpc5567qrtech', desc: 'NXP MPC5567 QRTech' },
    { name: 'mpc5554_sim', desc: 'NXP MPC5554 Simulator' },
    { name: 'mpc5516_it_mpu', desc: 'NXP MPC5516 IT MPU' },
    { name: 'mpc5604p_xpc560p', desc: 'NXP MPC5604P XPC560P' },
    { name: 'mpc5748g_mpc574xg_mb', desc: 'NXP MPC5748G MPC574xG MB' },
    { name: 'mpc5777m_mpc57xx_mb', desc: 'NXP MPC5777M MPC57xx MB' },
    { name: 'rpi_2', desc: 'Raspberry Pi 2' },
    { name: 'gnulinux', desc: 'GNU/Linux Platform' },
    { name: 'rpi_1', desc: 'Raspberry Pi 1' },
    { name: 'mpc5602b_xpc560b', desc: 'NXP MPC5602B XPC560B' },
    { name: 'mpc5668_gkit_v2', desc: 'NXP MPC5668 GKIT V2' },
    { name: 'hcs12_elmicro_tboard', desc: 'HCS12 ElMicro TBoard' },
    { name: 'mpc5606b_xpc560b', desc: 'NXP MPC5606B XPC560B' },
    { name: 'mpc5643l_spc56xl', desc: 'NXP MPC5643L SPC56XL' },
    { name: 'mpc551xsim', desc: 'NXP MPC551x Simulator' }
];

// Load boards
function loadBoards() {
    const boardList = document.getElementById('board-list');
    if (!boardList) return;

    boardList.innerHTML = '';

    boards.forEach(board => {
        const boardItem = document.createElement('div');
        boardItem.className = 'board-item';
        boardItem.setAttribute('data-board-name', board.name.toLowerCase());
        boardItem.innerHTML = `
            <h4>${board.name}</h4>
            <p>${board.desc}</p>
        `;
        boardList.appendChild(boardItem);
    });
}

// Initialize board search
function initializeBoardSearch() {
    const searchInput = document.getElementById('board-search');
    if (!searchInput) return;

    searchInput.addEventListener('input', function() {
        const searchTerm = this.value.toLowerCase();
        const boardItems = document.querySelectorAll('.board-item');

        boardItems.forEach(item => {
            const boardName = item.getAttribute('data-board-name');
            const boardText = item.textContent.toLowerCase();

            if (boardName.includes(searchTerm) || boardText.includes(searchTerm)) {
                item.style.display = 'block';
            } else {
                item.style.display = 'none';
            }
        });
    });
}

// Smooth scroll for internal links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        const href = this.getAttribute('href');
        if (href.length > 1) {
            const targetSection = document.querySelector(href);
            if (targetSection && !targetSection.classList.contains('section')) {
                e.preventDefault();
                targetSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }
    });
});

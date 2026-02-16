// Node.js script to add light mode support to all wireframe HTML files
const fs = require('fs');
const path = require('path');

const lightModeCSS = `
    /* === LIGHT MODE === */
    [data-theme="light"] {
      /* Backgrounds - Light Mode */
      --bg-primary: #F5F7FA;
      --bg-secondary: #FFFFFF;
      --bg-tertiary: #E8EAED;
      --bg-hover: #DFE1E6;

      /* Borders - Light Mode */
      --border-primary: #C1C7D0;
      --border-secondary: #DFE1E6;
      --border-accent: #A5ADBA;

      /* Text - Light Mode */
      --text-primary: #172B4D;
      --text-secondary: #5E6C84;
      --text-tertiary: #8993A4;
      --text-inverse: #FFFFFF;
    }`;

const themeToggleButton = `
          <button class="icon-btn" id="theme-toggle" title="Toggle theme">
            <span class="material-icons-outlined">light_mode</span>
          </button>
`;

const themeToggleScript = `
    // Theme Toggle
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
      const htmlElement = document.documentElement;
      const themeIcon = themeToggle.querySelector('.material-icons-outlined');

      // Load saved theme or default to dark
      const savedTheme = localStorage.getItem('theme') || 'dark';
      htmlElement.setAttribute('data-theme', savedTheme);
      updateThemeIcon(savedTheme);

      function updateThemeIcon(theme) {
        themeIcon.textContent = theme === 'dark' ? 'light_mode' : 'dark_mode';
        themeToggle.setAttribute('title', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
      }

      themeToggle.addEventListener('click', () => {
        const currentTheme = htmlElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

        htmlElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        updateThemeIcon(newTheme);
      });
    }
`;

const files = [
  'mobile.html',
  'historical.html',
  '3d-map.html',
  'devices.html',
  'settings.html'
];

files.forEach(filename => {
  const filepath = path.join(__dirname, filename);

  if (!fs.existsSync(filepath)) {
    console.log(`Skipping ${filename} - file not found`);
    return;
  }

  let content = fs.readFileSync(filepath, 'utf8');

  // Add light mode CSS after :root closing brace
  if (!content.includes('[data-theme="light"]')) {
    content = content.replace(
      /(\s*})\s*\n\s*\/\* === RESET/,
      `$1${lightModeCSS}\n\n    /* === RESET`
    );
    console.log(`✓ Added light mode CSS to ${filename}`);
  }

  // Add theme toggle button in header (different patterns for different files)
  if (!content.includes('id="theme-toggle"')) {
    // For mobile.html - add after hamburger menu
    if (filename === 'mobile.html') {
      content = content.replace(
        /(<div class="header-actions">)/,
        `$1${themeToggleButton}`
      );
    } else {
      // For other files - add in header-right or similar section
      content = content.replace(
        /(<button class="icon-btn">[\s\S]*?<span class="material-icons-outlined">filter_list<\/span>[\s\S]*?<\/button>)/,
        `${themeToggleButton}$1`
      );
    }
    console.log(`✓ Added theme toggle button to ${filename}`);
  }

  // Add theme toggle script before closing </script> tag
  if (!content.includes('Theme Toggle')) {
    content = content.replace(
      /(<script>)/,
      `$1${themeToggleScript}`
    );
    console.log(`✓ Added theme toggle script to ${filename}`);
  }

  fs.writeFileSync(filepath, content, 'utf8');
  console.log(`✅ Updated ${filename}\n`);
});

console.log('All wireframes updated with light mode support!');

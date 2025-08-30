// Toggle between forms
document.getElementById('signupSwitchButton').addEventListener('click', () => {
    document.getElementById('loginForm').classList.add('hidden');
    document.getElementById('signupForm').classList.remove('hidden');
});

document.getElementById('backToLoginButton').addEventListener('click', () => {
    document.getElementById('signupForm').classList.add('hidden');
    document.getElementById('loginForm').classList.remove('hidden');
});

// Handle Login
document.getElementById('loginSubmitButton').addEventListener('click', (e) => {
    e.preventDefault();

    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;

    fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    })
        .then(res => res.json())
        .then(data => {
            console.log(data);
            if (data.status === 'success') {
                window.location.href = data.redirect;
            } else {
                alert(data.message || 'Login failed');
            }
        })
        .catch(err => console.error(err));
});

// Handle Sign Up
document.getElementById('signupButton').addEventListener('click', (e) => {
    e.preventDefault();

    const username = document.getElementById('signupUsername').value;
    const email = document.getElementById('signupEmail').value;
    const password = document.getElementById('signupPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;

    if (password !== confirmPassword) {
        alert("Passwords do not match!");
        return;
    }

    fetch('/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password })
    })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                document.getElementById('signupForm').classList.add('hidden');
                document.getElementById('loginForm').classList.remove('hidden');
                alert("✅ Sign up successful! Please login.");

            } else {
                alert(data.message || 'Sign up failed');
            }
        })
        .catch(err => console.error(err));
});
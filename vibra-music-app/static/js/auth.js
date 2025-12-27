// tabs & forms
const tabSignIn = document.getElementById('tab-signin');
const tabSignUp = document.getElementById('tab-signup');
const signInForm = document.getElementById('signin-form');
const signUpForm = document.getElementById('signup-form');
const forgotForm = document.getElementById('forgot-form');
const forgotLink = document.getElementById('forgot-link');
const forgotBack = document.getElementById('forgot-back');

const signinMsg = document.getElementById('signin-msg');
const signupMsg = document.getElementById('signup-msg');
const forgotMsg = document.getElementById('forgot-msg');

// Validation functions
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePassword(password) {
    return password.length >= 6;
}

function validateUsername(username) {
    return username.length >= 4;
}

// UI helpers
function showTab(which){
    if(tabSignIn) tabSignIn.classList.remove('active');
    if(tabSignUp) tabSignUp.classList.remove('active');
    if(signInForm) signInForm.classList.add('hidden');
    if(signUpForm) signUpForm.classList.add('hidden');
    if(forgotForm) forgotForm.classList.add('hidden');
    if(signinMsg) signinMsg.textContent = '';
    if(signupMsg) signupMsg.textContent = '';
    if(forgotMsg) forgotMsg.textContent = '';

    if(which === 'signin'){
        if(tabSignIn) tabSignIn.classList.add('active');
        if(signInForm) signInForm.classList.remove('hidden');
    } else if(which === 'signup'){
        if(tabSignUp) tabSignUp.classList.add('active');
        if(signUpForm) signUpForm.classList.remove('hidden');
    } else if(which === 'forgot'){
        if(forgotForm) forgotForm.classList.remove('hidden');
    }
}

document.addEventListener('DOMContentLoaded', () => {
        if(tabSignIn) tabSignIn.classList.remove('active');
        if(tabSignUp) tabSignUp.classList.remove('active');
        if(signInForm) signInForm.classList.add('hidden');
        if(signUpForm) signUpForm.classList.add('hidden');
        if(forgotForm) forgotForm.classList.add('hidden');
        if(signinMsg) signinMsg.textContent = '';
        if(signupMsg) signupMsg.textContent = '';
        if(forgotMsg) forgotMsg.textContent = '';

        if(which === 'signin'){
            if(tabSignIn) tabSignIn.classList.add('active');
            if(signInForm) signInForm.classList.remove('hidden');
        } else if(which === 'signup'){
            if(tabSignUp) tabSignUp.classList.add('active');
            if(signUpForm) signUpForm.classList.remove('hidden');
        } else if(which === 'forgot'){
            if(forgotForm) forgotForm.classList.remove('hidden');
        }
    }

    // event listeners
    if(tabSignIn) tabSignIn.addEventListener('click', (e) => { e.preventDefault(); showTab('signin'); });
    if(tabSignUp) tabSignUp.addEventListener('click', (e) => { e.preventDefault(); showTab('signup'); });
    if(forgotLink) forgotLink.addEventListener('click', (e) => {
        e.preventDefault();
        showTab('forgot');
    });
    if(forgotBack) forgotBack.addEventListener('click', (e) => {
        e.preventDefault();
        showTab('signin');
    });

    // Form validation
    if(signInForm) signInForm.addEventListener('submit', (e) => {
        const identifier = document.getElementById('signin-identifier').value;
        const password = document.getElementById('signin-password').value;
        if(!identifier || !password) {
            e.preventDefault();
            if(signinMsg) signinMsg.textContent = 'Please fill all fields.';
        }
    });

    if(signUpForm) signUpForm.addEventListener('submit', (e) => {
        const username = document.getElementById('signup-username').value;
        const email = document.getElementById('signup-email').value;
        const password = document.getElementById('signup-password').value;
        const confirm = document.getElementById('signup-password2').value;
        if(!validateUsername(username)) {
            e.preventDefault();
            if(signupMsg) signupMsg.textContent = 'Username must be at least 4 characters.';
        } else if(!validateEmail(email)) {
            e.preventDefault();
            if(signupMsg) signupMsg.textContent = 'Invalid email.';
        } else if(!validatePassword(password)) {
            e.preventDefault();
            if(signupMsg) signupMsg.textContent = 'Password must be at least 6 characters.';
        }
    });

    // default to signin
    // showTab('signin');
});
            saveUsers(users);
            // sign them in
            setCurrentUser(users[idx]);
            forgotMsg.textContent = 'Password updated — signing in…';
            setTimeout(()=>{ window.location.href = 'index.html'; }, 700);
        });
    });

    // if user already signed-in, show a small signed-in panel and allow sign out
    try {
        const cur = localStorage.getItem(CURRENT_KEY);
        if(cur){
            const parsed = JSON.parse(cur);
            // hide forms
            signInForm.classList.add('hidden');
            signUpForm.classList.add('hidden');
            forgotForm.classList.add('hidden');

            // insert a small signed-in box in the right column
            const authRight = document.querySelector('.auth-right');
            if(authRight){
                const signedDiv = document.createElement('div');
                signedDiv.id = 'signed-state';
                signedDiv.className = 'signed-state';
                const name = parsed.username || parsed.email || 'user';
                signedDiv.innerHTML = `<p>You are currently signed in as <strong>${name}</strong>.</p>` +
                    `<div class="form-row"><button id="signout-now" class="btn">Sign out</button><button id="switch-account" class="btn primary">Switch account</button></div>`;
                // place at top
                authRight.insertBefore(signedDiv, authRight.firstChild);

                // sign out handlers
                const signoutNow = document.getElementById('signout-now');
                const switchAccount = document.getElementById('switch-account');
                if(signoutNow) signoutNow.addEventListener('click', ()=>{ localStorage.removeItem(CURRENT_KEY); window.location.reload(); });
                if(switchAccount) switchAccount.addEventListener('click', ()=>{ localStorage.removeItem(CURRENT_KEY); /* after removing, give user the signin form */ showTab('signin'); document.getElementById('signin-identifier').value = ''; document.getElementById('signin-password').value = ''; const el = document.getElementById('signed-state'); if(el) el.remove(); });
            }
        }
    } catch(e){ }

});

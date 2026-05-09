const TOKEN_KEY = 'tongping_token';
const USER_KEY = 'tongping_user';

export type LoginUser = {
  username: string;
  displayName: string;
};

export function saveSession(token: string, user: LoginUser) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) ?? '';
}

export function getUser(): LoginUser | null {
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw) as LoginUser;
  } catch {
    clearSession();
    return null;
  }
}

export function isLoggedIn() {
  return Boolean(getToken());
}


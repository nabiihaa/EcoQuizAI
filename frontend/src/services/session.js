export function readStoredUser() {
  const storedUser = localStorage.getItem("user");
  try {
    return JSON.parse(storedUser);
  } catch {
    return null;
  }
}

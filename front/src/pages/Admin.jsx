import { useEffect, useRef, useState } from "react";
import { getAuthInfo } from "../../utils/auth";

const USERS_API = "/api/admin/users";

async function getErrorMessage(response, fallback) {
  const body = await response.json().catch(() => null);
  return body?.message || fallback;
}

function DeleteUserDialog({ user, onCancel, onConfirm, isDeleting }) {
  const dialogRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (dialog && !dialog.open) {
      dialog.showModal();
    }

    return () => {
      if (dialog?.open) {
        dialog.close();
      }
    };
  }, []);

  return (
    <dialog
      ref={dialogRef}
      className="delete-user-dialog"
      aria-labelledby="delete-user-title"
      aria-describedby="delete-user-description"
      onCancel={(event) => {
        event.preventDefault();
        if (!isDeleting) onCancel();
      }}
    >
      <h2 id="delete-user-title">Delete user account?</h2>
      <p id="delete-user-description">
        Are you sure you want to delete the account for <strong>{user.email}</strong>?
        This action cannot be undone.
      </p>
      <div className="delete-user-dialog-actions">
        <button type="button" onClick={onCancel} disabled={isDeleting} autoFocus>
          Cancel
        </button>
        <button
          type="button"
          className="delete-user-confirm"
          onClick={onConfirm}
          disabled={isDeleting}
        >
          {isDeleting ? "Deleting..." : "Delete account"}
        </button>
      </div>
    </dialog>
  );
}

export default function AdminPage() {
  const { userId: currentUserId } = getAuthInfo();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deletingUserId, setDeletingUserId] = useState(null);
  const [userToDelete, setUserToDelete] = useState(null);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  useEffect(() => {
    const loadUsers = async () => {
      const token = localStorage.getItem("token");
      if (!token) {
        setError("You are not signed in. Please sign in again.");
        setLoading(false);
        return;
      }

      try {
        const response = await fetch(USERS_API, {
          headers: { Authorization: `Bearer ${token}` },
        });

        if (response.status === 401) {
          localStorage.removeItem("token");
          throw new Error("Your session has expired. Please sign in again.");
        }
        if (response.status === 403) {
          throw new Error("You do not have permission to view users.");
        }
        if (!response.ok) {
          throw new Error(
            await getErrorMessage(
              response,
              `Failed to load users (${response.status}).`
            )
          );
        }

        const data = await response.json();
        if (!Array.isArray(data.users)) {
          throw new Error("The server returned an unexpected response.");
        }
        setUsers(data.users);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Failed to load users."
        );
      } finally {
        setLoading(false);
      }
    };

    loadUsers();
  }, []);

  const confirmDeleteUser = async () => {
    const user = userToDelete;
    if (!user) return;
    setDeletingUserId(user.id);
    setError(null);
    setSuccessMessage(null);
    try {
      const response = await fetch(`${USERS_API}/${user.id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
      });

      if (response.status === 401) {
        localStorage.removeItem("token");
        throw new Error("Your session has expired. Please sign in again.");
      }
      if (response.status === 403) {
        throw new Error("You do not have permission to delete users.");
      }
      if (!response.ok) {
        throw new Error(
          await getErrorMessage(
            response,
            `Failed to delete user (${response.status}).`
          )
        );
      }

      setUsers((currentUsers) => currentUsers.filter((item) => item.id !== user.id));
      setSuccessMessage(`User ${user.email} was deleted successfully.`);
      setUserToDelete(null);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Failed to delete user."
      );
      setSuccessMessage(null);
      setUserToDelete(null);
    } finally {
      setDeletingUserId(null);
    }
  };

  return (
    <section className="admin-page admin-users" aria-busy={loading}>
      <header className="admin-page-header">
        <div>
          <h1>User management</h1>
        </div>
      </header>
      {loading && (
        <p className="admin-feedback admin-feedback-neutral" role="status">
          Loading users...
        </p>
      )}
      {error && (
        <p className="admin-feedback admin-feedback-error" role="alert">
          {error}
        </p>
      )}
      {successMessage && (
        <p className="admin-feedback admin-feedback-success" role="status">
          {successMessage}
        </p>
      )}
      {!loading && !error && users.length === 0 && (
        <div className="admin-empty-state">
          <h2>No registered users</h2>
          <p>New accounts will appear here.</p>
        </div>
      )}
      {!loading && users.length > 0 && (
        <div className="admin-surface">
          <div className="admin-users-table-wrapper">
            <table className="admin-users-table">
              <thead>
                <tr>
                  <th scope="col">No.</th>
                  <th scope="col">ID</th>
                  <th scope="col">First name</th>
                  <th scope="col">Last name</th>
                  <th scope="col">Email</th>
                  <th scope="col">Role</th>
                  <th scope="col">Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user, index) => (
                  <tr key={user.id}>
                    <td>{index + 1}</td>
                    <td>{user.id}</td>
                    <td>{user.first_name}</td>
                    <td>{user.last_name}</td>
                    <td>{user.email}</td>
                    <td>
                      <span className={`admin-role-badge admin-role-${user.role}`}>
                        {user.role}
                      </span>
                    </td>
                    <td>
                      {currentUserId !== null &&
                        String(user.id) !== currentUserId && (
                          <button
                            type="button"
                            className="admin-button admin-button-hard"
                            disabled={deletingUserId !== null}
                            onClick={() => {
                              setError(null);
                              setSuccessMessage(null);
                              setUserToDelete(user);
                            }}
                          >
                            {deletingUserId === user.id ? "Deleting..." : "Delete"}
                          </button>
                        )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      {userToDelete && (
        <DeleteUserDialog
          user={userToDelete}
          onCancel={() => setUserToDelete(null)}
          onConfirm={confirmDeleteUser}
          isDeleting={deletingUserId === userToDelete.id}
        />
      )}
    </section>
  );
}

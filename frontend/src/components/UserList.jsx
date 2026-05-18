function UserList({ users, onDeleteUser, onEditUser, onUndoUser }) {
  return (
    <section className="card">
      <h2>Usuarios cadastrados</h2>

      {users.length === 0 ? (
        <p>Nenhum usuario encontrado.</p>
      ) : (
        <ul className="user-list">
          {users.map((user) => (
            <li key={user.user_id} className="user-item">
              <div>
                <strong>{user.name}</strong>
                <span>{user.email}</span>
                <span>{user.birth_date}</span>
              </div>

              <button className="edit-button" onClick={() => onEditUser(user)}>
                Editar
              </button>

              <button
                className="undo-button"
                onClick={() => onUndoUser(user.user_id)}
              >
                Desfazer edicao
              </button>

              <button
                className="delete-button"
                onClick={() => onDeleteUser(user.user_id)}
              >
                Excluir
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default UserList;

function UserList({ users, onDeleteUser, onEditUser, onUndoUser }) {
  return (
    <section className="card">
      <div className="list-heading">
        <div>
          <span className="card-kicker">Base de clientes</span>
          <h2>Usuarios cadastrados</h2>
        </div>
        <span className="count-badge">{users.length}</span>
      </div>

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

              <div className="item-actions">
                <button
                  type="button"
                  className="edit-button"
                  onClick={() => onEditUser(user)}
                >
                  Editar
                </button>
                <button
                  type="button"
                  className="undo-button"
                  onClick={() => onUndoUser(user.user_id)}
                >
                  Desfazer
                </button>
                <button
                  type="button"
                  className="delete-button"
                  onClick={() => onDeleteUser(user.user_id)}
                >
                  Excluir
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default UserList;

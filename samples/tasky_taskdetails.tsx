// TaskDetailsPage.tsx — JSX-розмітка сторінки (основний return)
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <Link className="text-sm font-semibold text-teal-700 hover:text-teal-800" to={`/teams/${teamId}/projects/${projectId}`}>
            Back to board
          </Link>
          <h1 className="mt-2 text-2xl font-bold">{task?.title ?? 'Task'}</h1>
          <p className="mt-1 text-sm text-slate-500">{project?.name ?? 'Project'} task details.</p>
        </div>
        {task && (
          <div className="flex gap-2">
            <button className="btn-secondary" type="button" onClick={() => setIsEditing((current) => !current)}>
              {isEditing ? <X className="h-4 w-4" /> : <Pencil className="h-4 w-4" />}
              {isEditing ? 'Cancel' : 'Edit'}
            </button>
            <button className="btn-secondary border-rose-200 text-rose-700 hover:bg-rose-50" type="button" onClick={() => void deleteTask()}>
              <Trash2 className="h-4 w-4" />
              Delete
            </button>
          </div>
        )}
      </div>

      <StatusMessage error={error} />

      {task ? (
        <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
          {isEditing ? (
            <TaskEditForm
              labels={labels}
              members={members}
              project={project}
              task={task}
              onSubmit={updateTask}
            />
          ) : (
            <section className="panel p-6">
              <div className="flex flex-wrap items-center gap-2">
                <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${priorityTone[task.priority]}`}>
                  {priorityLabel[task.priority]}
                </span>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-600">
                  {statusLabel[task.status]}
                </span>
                {column && (
                  <span className="rounded-full bg-teal-50 px-2.5 py-1 text-xs font-semibold text-teal-800">
                    {column.name}
                  </span>
                )}
              </div>

              <div className="mt-6">
                <h2 className="font-semibold">Description</h2>
                <p className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{task.description || 'No description.'}</p>
              </div>

              <div className="mt-6 grid gap-4 sm:grid-cols-2">
                <InfoBlock icon={UsersRound} title="Assignees">
                  {assignees.length > 0 ? (
                    <div className="space-y-2">
                      {assignees.map((member) => (
                        <div key={member.userId}>
                          <p className="font-medium text-slate-800">{member.userName}</p>
                          <p className="text-xs text-slate-500">{member.email}</p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <span className="text-slate-500">Unassigned</span>
                  )}
                </InfoBlock>
                <InfoBlock icon={CalendarClock} title="Deadline">
                  {task.deadlineUtc ? new Date(task.deadlineUtc).toLocaleString() : <span className="text-slate-500">No deadline</span>}
                </InfoBlock>
                <InfoBlock icon={Tags} title="Labels">
                  {task.labels.length > 0 ? (
                    <div className="flex flex-wrap gap-2">
                      {task.labels.map((label) => (
                        <span className="rounded-full px-2 py-1 text-xs font-semibold text-white" key={label.id} style={{ backgroundColor: label.color }}>
                          {label.name}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <span className="text-slate-500">No labels</span>
                  )}
                </InfoBlock>
                <InfoBlock icon={MessageSquarePlus} title="Activity">
                  <span>{task.commentsCount} comments</span>
                </InfoBlock>
              </div>
            </section>
          )}

          <aside className="panel p-5">
            <h2 className="flex items-center gap-2 font-semibold">
              <MessageSquarePlus className="h-5 w-5 text-teal-700" />
              Comments
            </h2>
            <div className="mt-4 max-h-[420px] space-y-3 overflow-y-auto">
              {comments.map((comment) => (
                <div className="rounded-md bg-slate-50 p-3 text-sm" key={comment.id}>
                  <p className="text-slate-800">{comment.body}</p>
                  <p className="mt-2 text-xs text-slate-500">{new Date(comment.createdAtUtc).toLocaleString()}</p>
                </div>
              ))}
              {comments.length === 0 && <p className="text-sm text-slate-500">No comments yet.</p>}
            </div>
            <form className="mt-4 space-y-3" onSubmit={addComment}>
              <textarea className="input min-h-24 resize-y" name="body" maxLength={4000} required />
              <button className="btn-secondary w-full" type="submit">
                Add comment
              </button>
            </form>
          </aside>
        </div>
      ) : (
        <EmptyState icon={MessageSquarePlus} title="Loading task" description="Task details are loading." />
      )}
    </div>
  );
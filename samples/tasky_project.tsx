// ProjectPage.tsx — JSX-розмітка сторінки (основний return)
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <Link className="text-sm font-semibold text-teal-700 hover:text-teal-800" to={`/teams/${teamId}`}>
            Back to team
          </Link>
          <h1 className="mt-2 text-2xl font-bold">{project?.name ?? 'Project'}</h1>
          <p className="mt-1 text-sm text-slate-500">{project?.description || 'Kanban board and task details.'}</p>
        </div>
        <form className="flex w-full gap-2 sm:w-auto" onSubmit={search}>
          <input className="input min-w-0 sm:w-72" onChange={(event) => setQuery(event.target.value)} placeholder="Search tasks" value={query} />
          <button className="btn-secondary" type="submit">
            <Search className="h-4 w-4" />
          </button>
        </form>
      </div>

      <StatusMessage error={error} />

      {columns.length === 0 ? (
        <div className="panel p-6">
          <EmptyState icon={SquareKanban} title="No columns" description="Add columns before creating tasks." />
          <button className="btn-primary mt-4" type="button" onClick={addDefaultColumns}>
            <Plus className="h-4 w-4" />
            Add default board
          </button>
        </div>
      ) : (
        <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
          <section className="overflow-x-auto pb-2">
            <div className="grid min-w-[760px] auto-cols-fr grid-flow-col gap-4">
              {columns.map((column) => (
                <div
                  className={`rounded-lg border p-3 transition ${
                    dragOverColumnId === column.id
                      ? 'border-teal-300 bg-teal-50'
                      : 'border-slate-200 bg-slate-100/70'
                  }`}
                  key={column.id}
                  onDragOver={(event) => {
                    event.preventDefault();
                    event.dataTransfer.dropEffect = 'move';
                    setDragOverColumnId(column.id);
                  }}
                  onDragLeave={() => setDragOverColumnId((current) => (current === column.id ? null : current))}
                  onDrop={(event) => dropTask(event, column)}
                >
                  <div className="mb-3 flex items-center justify-between">
                    <h2 className="font-semibold">{column.name}</h2>
                    <span className="text-xs font-semibold text-slate-500">{statusLabel[column.mappedStatus]}</span>
                  </div>
                  <div className="space-y-3">
                    {tasks
                      .filter((task) => task.columnId === column.id)
                      .map((task) => (
                        <article
                          className={`rounded-lg border border-slate-200 bg-white p-4 shadow-sm transition ${
                            draggedTaskId === task.id ? 'opacity-60' : ''
                          }`}
                          draggable
                          key={task.id}
                          onDragEnd={() => {
                            setDraggedTaskId(null);
                            setDragOverColumnId(null);
                          }}
                          onDragStart={(event) => dragTask(event, task)}
                        >
                          <div className="flex gap-2">
                            <GripVertical className="mt-0.5 h-4 w-4 shrink-0 cursor-grab text-slate-400" />
                            <Link className="block min-w-0 flex-1 text-left" to={`/teams/${teamId}/projects/${projectId}/tasks/${task.id}`}>
                              <h3 className="font-semibold">{task.title}</h3>
                              {task.description && <p className="mt-1 line-clamp-2 text-sm text-slate-500">{task.description}</p>}
                            </Link>
                          </div>
                          <div className="mt-3 flex flex-wrap items-center gap-2">
                            <span className={`rounded-full px-2 py-1 text-xs font-semibold ${priorityTone[task.priority]}`}>
                              {priorityLabel[task.priority]}
                            </span>
                            {task.labels.map((label) => (
                              <span className="rounded-full px-2 py-1 text-xs font-semibold text-white" key={label.id} style={{ backgroundColor: label.color }}>
                                {label.name}
                              </span>
                            ))}
                          </div>
                          <div className="mt-3 flex items-center justify-between gap-2">
                            <span className="text-xs text-slate-500">{task.commentsCount} comments</span>
                            {task.assigneeUserIds.length > 0 && (
                              <span className="inline-flex min-w-0 items-center gap-1 text-xs text-slate-500">
                                <UsersRound className="h-3.5 w-3.5 shrink-0" />
                                <span className="truncate">{formatAssignees(task.assigneeUserIds, memberById)}</span>
                              </span>
                            )}
                          </div>
                        </article>
                      ))}
                  </div>
                </div>
              ))}
            </div>
          </section>

          <aside className="space-y-4">
            <TaskForm columns={columns} labels={labels} members={members} onSubmit={createTask} />
            <ColumnForm nextPosition={columns.length + 1} onSubmit={addColumn} />
          </aside>
        </div>
      )}
    </div>
  );
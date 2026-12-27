import { createContext, startTransition, useContext, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { overview, workspaces } from '../routes/routeConfig'

const DemoWorkspace = createContext(null)

export function DemoWorkspaceProvider({ children }) {
  const [workspace, setWorkspace] = useState(null)
  const navigate = useNavigate()

  function select(choice) {
    if (!workspaces.includes(choice)) return
    startTransition(() => {
      setWorkspace(choice)
      navigate(overview(choice))
    })
  }

  function exit() {
    // Change scope and location together so the old page cannot redirect on exit.
    startTransition(() => {
      setWorkspace(null)
      navigate('/', { replace: true })
    })
  }

  return (
    <DemoWorkspace.Provider value={{ workspace, select, exit }}>
      {children}
    </DemoWorkspace.Provider>
  )
}

export function useDemoWorkspace() {
  return useContext(DemoWorkspace)
}

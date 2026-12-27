import { createContext, startTransition, useContext, useReducer } from 'react'
import { demoSession, signedOut } from '../routes/workflow'
import { useNavigate } from 'react-router-dom'
import { overview, workspaces } from '../routes/routeConfig'

const DemoWorkspace = createContext(null)

export function DemoWorkspaceProvider({ children }) {
  const [session, dispatch] = useReducer(demoSession, signedOut)
  const chooseStudy = id => dispatch({ type: 'study', id })
  const navigate = useNavigate()

  function select(choice) {
    if (!workspaces.includes(choice)) return
    startTransition(() => {
      dispatch({ type: 'select', workspace: choice })
      navigate(overview(choice))
    })
  }

  function exit() {
    // Change scope and location together so the old page cannot redirect on exit.
    startTransition(() => {
      dispatch({ type: 'exit' })
      navigate('/', { replace: true })
    })
  }

  return (
    <DemoWorkspace.Provider value={{ ...session, chooseStudy, select, exit }}>
      {children}
    </DemoWorkspace.Provider>
  )
}

export function useDemoWorkspace() {
  return useContext(DemoWorkspace)
}

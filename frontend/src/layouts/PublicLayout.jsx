import { Header, Footer, SimulationBanner } from '../components/common/Site'

export default function PublicLayout({ children, simulated = false }) {
  return (
    <>
      <Header />
      {simulated && <SimulationBanner />}
      <main>{children}</main>
      <Footer />
    </>
  )
}

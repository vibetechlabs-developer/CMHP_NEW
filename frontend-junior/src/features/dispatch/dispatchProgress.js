export function gateDispatchProgress(order) {
  const stages = order.stages || []
  const confirmation = stages.find((stage) => stage.key === 'order_created')
  if (confirmation?.status === 'green') return order

  // Older tracking responses can report completed stages on draft orders.
  return {
    ...order,
    stages: stages.map((stage) => (
      stage === confirmation ? stage : { ...stage, status: 'white' }
    )),
    done_count: 0,
    can_confirm_dispatch: false,
    blocking_stage: 'Confirm the sales order to continue',
  }
}

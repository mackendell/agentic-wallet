# Contract card

EVM only: `references/chains/evm.md`. Other Chain → "I can't do contract calls on <Chain> yet." Stop. No `send_contract_transaction` tool → "Your CoinWallet service is too old. Say update CoinWallet." Stop.

1. `get_addresses {walletId, pageIndex: 1, pageSize: 100}`. Use the Chain's coin address.
2. Get from the user: contract address + `data` (0x hex), or a message to sign. Never write `data` yourself. No contract address → "I can't deploy contracts yet." Stop.
3. What `data` does, by its first 4 bytes. Address = `0x` + last 40 hex of the next 64. 64 `f` = "unlimited".
   `0x095ea7b3` approve(spender, amount) · `0xa9059cbb` transfer(to, amount) · `0xd0e30db0` deposit() · `0x2e1a7d4d` withdraw(amount). Other → "I can't read what this call does."
4. Gas: `get_address_balance {addressId}`. 0 → send card's top-up line. Stop.
5. Check, one message: "Contract call · <Chain> <Testnet or Mainnet> · from <wallet> · contract <full address> · does: <step 3> · sends <amount or 0> <gas coin> · Remark: <note> · Fee: shown in the App. Reply yes to send." Mainnet: add "Mainnet: real money." Unlimited: add "This lets <spender> take all your <token>."
6. Yes = plain yes alone. Then `get_wallet {walletId}`: not `ONLINE` → stop.
7. `send_contract_transaction {addressId, toAddress, data, amount: "<string>", comment}` once. `amount` in coin (ETH), not wei; leave it out for 0. `comment` = the Remark: plain words, ≤120 characters, never "".
8. Say: "Submitted. In the App: "Activity" → the "DApp Interact" request → "Approve" within 15 minutes, then tell me done."

## Sign

- Plain text: `signType` 1. Text starting `0x` → "I can't sign hex bytes yet." Stop.
- Typed data (EIP-712, Permit): `signType` 2, `signText` = the JSON. Needs `types`, `primaryType`, `domain`, `message`, else "This isn't valid typed data." Stop. `domain.chainId` must be the wallet's: ETH 1/11155111, BSC 56/97, POL 137/80002, ARB1 42161/421614, OP 10/11155420, BASE 8453/84532 (Mainnet/Testnet). Else say both and stop.
- Check: "Sign · <Chain> <net> · from <wallet> · <full text, or primaryType + spender + value + deadline> · Reply yes to sign." Permit: add "This lets <spender> move your tokens."
- After yes + `get_wallet`: `send_contract_sign {addressId, signType, signText}` once (no comment). Step 8 with "DApp Sign".

## After

- "done" → `get_transactions {walletId, pageIndex: 1, pageSize: 20}` once, match `bundleId`. Call `APPROVED` → "Sent: <txHash>" + its Explorer link. Sign `APPROVED` → "Signed in the App. I can't read the signature back yet." `ERROR` → "Status: ERROR." Never retry.

## Traps

- "fee must be a numeric string" = gas estimate failed: the call would fail (wrong data, too little coin). Never change `data` yourself.
- "insufficient miner fees, please reduce the sending amount" = too little gas coin.
- "there is an unapproved DApp transaction" = an older request waits; none made. Say "Approve or reject it in the App first."
- Other error: `get_transactions` once; only a new `bundleId` is yours.

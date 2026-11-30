Vagrant.configure("2") do |config|
  config.vm.define "k8s-node" do |node|
    node.vm.box      = "bento/rockylinux-9"
    node.vm.hostname = "k8s-node"
    node.vm.network "private_network", ip: "192.168.56.30"

    # La cartella del Mac arriva nella VM in /vagrant, copiata con rsync:
    # solo dal Mac verso la VM, e solo con vagrant up, reload o rsync
    node.vm.synced_folder ".", "/vagrant", type: "rsync",
      rsync__exclude: [".git/", ".vagrant/"]

    node.vm.provider "virtualbox" do |vb|
      vb.name   = "k8s-node"
      vb.cpus   = 2
      vb.memory = 5120
    end
  end
